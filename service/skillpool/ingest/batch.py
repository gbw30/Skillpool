"""Read a folder's documents through the Message Batches API, at half the price of ingesting them.

The answers go into the extraction cache, so `ingest-dir` on the same folder afterwards finds
every document already read. A batch takes up to a day (usually under an hour). Its id is kept
beside the cache: a run that is stopped while waiting picks the same batch up again and does not
pay for a second one. Documents that do not fit today's budget are not sent: run it again
tomorrow, before `ingest-dir`, which would read them at full price.
"""
import logging
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .. import config, llm
from . import extract
from .parse import ParseError, parse_safely

log = logging.getLogger("skillpool.ingest")
POLL_SECONDS = 60


def _cost(text: str) -> float:
    """What one document may cost: half as much again as expected, so that a batch fits the budget it
    was measured against. Expected is 3 characters a token going in, and one token out per character
    plus 500, which matches what reading the first corpus came to ($0.29 at full price)."""
    tokens_in = (len(extract.SYSTEM) + 3000 + len(text)) / 3  # 3000: the output schema
    return 1.5 * config.BATCH_PRICE * (tokens_in * config.PRICE_IN + (500 + len(text)) * config.PRICE_OUT) / 1e6


def _collect(waiting: Path) -> int:
    """Wait for the batch named in `waiting`, store its answers, and return how many were usable."""
    batch_id = waiting.read_text().strip()
    while not llm.batch_ended(batch_id):
        log.info("waiting for batch %s", batch_id)
        time.sleep(POLL_SECONDS)
    read = 0
    for key, out in llm.batch_results(batch_id, extract.Extraction):
        if out is not None:
            extract.store(key, out)
            read += 1
    waiting.unlink()
    return read


def _text(file: Path) -> str | None:
    try:
        return parse_safely(file.read_bytes(), file.suffix.lower())[0]
    except ParseError:
        return None  # ingest-dir will record why


def read_folder(root: Path, files: list[Path]) -> dict:
    if not config.EXTRACT_CACHE_DIR:
        raise SystemExit("set EXTRACT_CACHE_DIR first: the answers are kept there for the ingest that follows")
    waiting = Path(config.EXTRACT_CACHE_DIR) / "batch.id"
    read = _collect(waiting) if waiting.exists() else 0
    users, cost, left, over = {}, 0.0, 0, 0
    budget = llm.budget_left()
    with ThreadPoolExecutor(config.INGEST_CONCURRENCY) as pool:  # each PDF is opened in a process of its own
        texts = list(pool.map(_text, files))
    for file, text in zip(files, texts):
        name = file.relative_to(root).as_posix()  # what ingest-dir calls it: part of the cache key
        if text is None:
            left += 1
            continue
        key = extract.cache_key(text, name)
        if extract.cached(key).exists():
            continue
        if len(text) > config.LONG_DOC_CHARS:
            left += 1  # read in several calls, by ingest-dir
            continue
        if cost + _cost(text) > budget:
            over += 1
            continue
        users[key] = extract.message(text, name)
        cost += _cost(text)
    if users:
        batch_id = llm.start_batch(extract.SYSTEM, users, extract.Extraction)
        waiting.parent.mkdir(parents=True, exist_ok=True)
        waiting.write_text(batch_id)
        log.info("sent batch %s documents=%d expected_usd_at_most=%.2f", batch_id, len(users), cost)
        read += _collect(waiting)
    return {"read": read, "sent": len(users), "leftForIngest": left, "overBudget": over}

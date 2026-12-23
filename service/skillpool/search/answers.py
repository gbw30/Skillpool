"""One search from question to written answer, kept for a while so that asking again costs nothing.

What a search costs does not depend on how many documents there are: the model reads the question,
then at most ANSWER_PEOPLE people with EVIDENCE_PER_PERSON passages each. What can be saved is the
same question asked again, which on a demo with suggested questions is common.
"""
import hashlib
import hmac
import json
import logging
from collections.abc import Iterator

from .. import config, graph
from . import query, synthesize
from .retrieve import search

log = logging.getLogger("skillpool.search")

# Raise it with any change to how people are found or ranked: for a week a stored answer would
# otherwise still show the old ranking.
_RULES = 2


def _key(question: str, mode: str) -> str:
    """A keyed hash, so the stored answers do not hold the questions. It also covers everything
    that shapes an answer besides the documents, so a deploy that changes one asks the model again."""
    same = " ".join(question.casefold().split()).rstrip("?!. ")
    rules = f"{_RULES} {config.VECTOR_FLOOR} {config.TEXT_ONLY_FLOOR} {config.SKILL_VECTOR_FLOOR}"
    made_by = (config.CLAUDE_MODEL, config.EMBED_MODEL, query._SYSTEM, synthesize._SYSTEM, rules, mode, same)
    secret = config.require("SERVICE_SIGNING_SECRET").encode()
    return hmac.new(secret, "\0".join(made_by).encode(), hashlib.sha256).hexdigest()


def respond(question: str, mode: str) -> Iterator[tuple[str, dict]]:
    """The events of one search: the ranked people, then the answer in pieces."""
    key = _key(question, mode)
    found = graph.run(graph.STORED_ANSWER, key=key, days=config.ANSWER_CACHE_DAYS)
    if found:
        yield "results", json.loads(found[0]["results"])
        yield "answer", {"text": found[0]["text"]}
        return
    version = graph.run(graph.CORPUS_VERSION)[0]["version"]
    results = search(question, mode)
    yield "results", results
    pieces = []
    for piece in synthesize.answer(question, results):
        pieces.append(piece)
        yield "answer", {"text": piece}
    if pieces == [synthesize.NO_SUMMARY]:
        return  # the model may do better next time
    try:
        # Not stored if documents were added or removed while the answer was being written.
        graph.run(
            graph.STORE_ANSWER, key=key, version=version, results=json.dumps(results), text="".join(pieces),
            days=config.ANSWER_CACHE_DAYS,
        )
    except Exception:  # the reader already has the answer
        log.exception("answer not stored")

"""HTTP layer: signatures, validation, rate limiting. Storage and the graph are stubbed."""
import datetime
import json
import time

import pytest
from fastapi.testclient import TestClient
from neo4j.exceptions import ServiceUnavailable

from skillpool import api, config, graph, signing, storage
from skillpool.search import answers

SECRET = "test-secret"


def fake_counts(stored: dict[str, dict]):
    """Stands in for the two search-count queries. The real ones are tested in test_integration.py.
    No answer is ever found stored: every search in this file is a first one."""
    def run(query, **p):
        if query in (graph.STORED_ANSWER, graph.STORE_ANSWER, graph.CORPUS_VERSION):
            return [{"version": 0}] if query == graph.CORPUS_VERSION else []
        if query == graph.FORGET_SEARCH_COUNTS:
            for key in [k for k, row in stored.items() if row.get("day", p["day"]) != p["day"] or row.get("week", p["week"]) != p["week"]]:
                del stored[key]
            return []
        assert query == graph.COUNT_SEARCH
        day = stored.setdefault(p["dayKey"], {"day": p["day"], "n": 0})
        week = stored.setdefault(p["weekKey"], {"week": p["week"], "n": 0})
        over = {"dayOver": day["n"] >= p["perDay"], "weekOver": week["n"] >= p["perWeek"]}
        if not any(over.values()):
            day["n"] += 1
            week["n"] += 1
        return [over]
    return run


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("SERVICE_SIGNING_SECRET", SECRET)
    monkeypatch.setattr(storage, "presign_upload", lambda key, ctype, size: {"url": "https://bucket", "fields": {"key": key, "Content-Type": ctype}})
    for hits, everyone in api._windows.values():
        hits.clear()
        everyone.clear()
    monkeypatch.setattr(graph, "run", fake_counts({}))
    monkeypatch.setattr(api, "_counted_day", "")
    return TestClient(api.app)


def call(client, method, path, body=None, secret=SECRET, headers=None):
    raw = json.dumps(body).encode() if body is not None else b""
    ts = str(int(time.time()))
    return client.request(method, path, content=raw, headers={
        "content-type": "application/json", "x-timestamp": ts,
        "x-signature": signing.sign(secret, ts, method, path, raw), "x-device-id": "a-device", **(headers or {}),
    })


def test_unsigned_and_wrongly_signed_requests_are_rejected(client):
    assert client.get("/stats").status_code == 401
    bad = call(client, "GET", "/stats", secret="wrong")
    assert bad.status_code == 401 and bad.json()["code"] == "unauthorized"


def test_upload_session_issues_one_upload_per_file(client):
    r = call(client, "POST", "/upload/session", {"files": [
        {"path": "team/Aaron Brown.pdf", "size": 1200}, {"path": "../notes.md", "size": 10},
    ]})
    assert r.status_code == 200
    body = r.json()
    job = body["jobId"]
    assert [u["fields"]["key"] for u in body["uploads"]] == [
        f"jobs/{job}/000/team/Aaron Brown.pdf", f"jobs/{job}/001/notes.md",
    ]
    assert body["uploads"][1]["fields"]["Content-Type"] == "text/markdown"


@pytest.mark.parametrize("files,code", [
    ([], "invalid_request"),
    ([{"path": "run.exe", "size": 10}], "unsupported_type"),
    ([{"path": "big.pdf", "size": config.MAX_FILE_BYTES + 1}], "invalid_request"),
    ([{"path": "a.pdf", "size": 0}], "invalid_request"),
    ([{"path": f"{i}.pdf", "size": 1} for i in range(config.MAX_FILES + 1)], "invalid_request"),
])
def test_upload_session_rejects_bad_manifests(client, files, code):
    r = call(client, "POST", "/upload/session", {"files": files})
    assert r.status_code == 400 and r.json()["code"] == code


def test_ingest_needs_uploaded_files(client, monkeypatch):
    monkeypatch.setattr(storage, "list_keys", lambda prefix: [])
    r = call(client, "POST", "/ingest", {"jobId": "0" * 32})
    assert r.status_code == 400 and r.json()["code"] == "nothing_uploaded"
    assert call(client, "POST", "/ingest", {"jobId": "../etc"}).status_code == 400


def test_search_is_rate_limited_per_client(client, monkeypatch):
    monkeypatch.setattr(answers, "search", lambda q, mode: {"confidence": "none", "skills": [], "projects": [], "people": []})
    monkeypatch.setattr(config, "SEARCH_RATE_PER_WEEK", 100)
    ip = {"x-client-ip": "203.0.113.9"}
    for _ in range(config.SEARCH_RATE_PER_MIN):
        assert call(client, "POST", "/search", {"q": "anyone?"}, headers=ip).status_code == 200
    assert call(client, "POST", "/search", {"q": "anyone?"}, headers=ip).status_code == 429
    assert call(client, "POST", "/search", {"q": "anyone?"}, headers={"x-client-ip": "203.0.113.10"}).status_code == 200


def test_search_streams_results_then_a_plain_statement_when_nothing_matches(client, monkeypatch):
    monkeypatch.setattr(answers, "search", lambda q, mode: {"confidence": "none", "skills": [], "projects": [], "people": []})
    text = call(client, "POST", "/search", {"q": "COBOL?"}).text
    events = [line.split(": ", 1)[1] for line in text.splitlines() if line.startswith("event: ")]
    assert events == ["results", "answer", "done"] and "no one is recommended" in text


def test_search_validates_input(client):
    assert call(client, "POST", "/search", {"q": ""}).status_code == 400
    assert call(client, "POST", "/search", {"q": "x" * 501}).status_code == 400
    assert call(client, "POST", "/search", {"q": "x", "mode": "cypher"}).status_code == 400


def test_unknown_person_is_404(client, monkeypatch):
    monkeypatch.setattr(graph, "run", lambda query, **params: [])
    assert call(client, "GET", "/person/does-not-exist").status_code == 404


def test_search_is_limited_for_everyone_together(client, monkeypatch):
    monkeypatch.setattr(config, "SEARCH_RATE_TOTAL_PER_MIN", 3)
    # A new address every time, as a caller who fakes the address header would send.
    assert [api.allow(f"10.0.0.{i}", now=100.0) for i in range(5)] == [True, True, True, False, False]
    assert api.allow("10.0.0.9", now=161.0)  # a minute later
    assert len(api._windows["search"][0]) == 1  # addresses that went quiet are forgotten, never all at once


def test_a_body_over_the_limit_is_refused_before_the_signature_is_checked(client, monkeypatch):
    monkeypatch.setattr(config, "MAX_REQUEST_BYTES", 1000)
    big = b"x" * 1001
    stated = client.post("/search", content=big, headers={"content-type": "application/json"})
    assert stated.status_code == 413 and stated.json()["code"] == "payload_too_large"

    def chunks():  # no stated length: counted as it arrives
        yield b"x" * 600
        yield b"x" * 600

    streamed = client.post("/search", content=chunks(), headers={"content-type": "application/json"})
    assert streamed.status_code == 413
    assert client.post("/search", content=b"x" * 1000, headers={"content-type": "application/json"}).status_code in (400, 401)


def test_odd_headers_are_refused_plainly(client):
    ts = str(int(time.time()))
    # A signature that is not ASCII is a wrong signature, not a crash.
    r = client.get("/stats", headers={"x-timestamp": ts, "x-signature": "\u00e9\u00e9".encode("utf-8")})
    assert r.status_code == 401
    # A correlation id of the wrong shape is replaced, not echoed back or logged.
    r = client.get("/healthz", headers={"x-correlation-id": "x" * 500})
    assert len(r.headers["x-correlation-id"]) == 32
    assert client.get("/healthz", headers={"x-correlation-id": "abc-123"}).headers["x-correlation-id"] == "abc-123"


def test_a_question_of_only_spaces_is_invalid(client):
    r = call(client, "POST", "/search", {"q": "   "})
    assert r.status_code == 400 and r.json()["code"] == "invalid_request"


def test_a_document_with_no_stored_file_opens_where_the_corpus_is_published(client, monkeypatch):
    doc = "ab" * 32
    monkeypatch.setattr(graph, "run", lambda query, **params: [{"key": None, "path": "resumes/Ana Lima.pdf"}])
    assert call(client, "GET", f"/documents/{doc}/url").status_code == 404
    monkeypatch.setattr(config, "SOURCE_BASE_URL", "https://example.org/corpus/")
    assert call(client, "GET", f"/documents/{doc}/url").json()["url"] == "https://example.org/corpus/resumes/Ana%20Lima.pdf"
    monkeypatch.setattr(graph, "run", lambda query, **params: [])
    assert call(client, "GET", f"/documents/{doc}/url").status_code == 404


def test_search_is_limited_per_address_per_day(client, monkeypatch):
    monkeypatch.setattr(answers, "search", lambda q, mode: {"confidence": "none", "skills": [], "projects": [], "people": []})
    monkeypatch.setattr(config, "SEARCH_RATE_PER_DAY", 2)
    monkeypatch.setattr(config, "SEARCH_RATE_PER_MIN", 100)
    ip = {"x-client-ip": "203.0.113.20"}
    assert [call(client, "POST", "/search", {"q": "x"}, headers=ip).status_code for _ in range(3)] == [200, 200, 429]
    refused = call(client, "POST", "/search", {"q": "x"}, headers=ip)
    assert refused.json()["code"] == "daily_limit" and 0 < int(refused.headers["retry-after"]) <= 86_401
    assert call(client, "POST", "/search", {"q": "x"}, headers={"x-client-ip": "203.0.113.21"}).status_code == 200


def test_a_visitor_gets_five_searches_a_week(client, monkeypatch):
    monkeypatch.setattr(answers, "search", lambda q, mode: {"confidence": "none", "skills": [], "projects": [], "people": []})
    monkeypatch.setattr(config, "SEARCH_RATE_PER_WEEK", 5)
    one = {"x-client-ip": "203.0.113.40", "x-device-id": "device-one"}
    assert [call(client, "POST", "/search", {"q": "x"}, headers=one).status_code for _ in range(6)] == [200] * 5 + [429]
    refused = call(client, "POST", "/search", {"q": "x"}, headers=one)
    assert refused.json()["code"] == "weekly_limit" and "this week's 5 searches" in refused.json()["message"]
    assert 0 < int(refused.headers["retry-after"]) <= 7 * 86_400 + 1
    # Another device behind the same address has its own five.
    assert call(client, "POST", "/search", {"q": "x"}, headers={**one, "x-device-id": "device-two"}).status_code == 200


@pytest.mark.parametrize("device", ["", "a|b", "x" * 81])
def test_a_search_without_a_device_id_is_refused_and_counts_nothing(client, monkeypatch, device):
    monkeypatch.setattr(api, "count_search", lambda *_: pytest.fail("counted"))
    r = call(client, "POST", "/search", {"q": "x"}, headers={"x-device-id": device})
    assert r.status_code == 403 and r.json()["code"] == "device_required"


UTC = datetime.timezone.utc


def test_the_week_starts_again_on_monday_utc(client, monkeypatch):
    monkeypatch.setattr(config, "SEARCH_RATE_PER_WEEK", 1)
    sunday = datetime.datetime(2027, 1, 3, 23, 59, 59, tzinfo=UTC)  # the ISO week that began on 28 December 2026
    count = lambda now: api.count_search("198.51.100.7", "device", now)
    assert count(datetime.datetime(2026, 12, 28, tzinfo=UTC)) == (False, False)
    assert count(sunday) == (False, True)  # New Year does not start a week
    assert count(sunday + datetime.timedelta(seconds=1)) == (False, False)
    assert api._next_monday(sunday) == datetime.datetime(2027, 1, 4, tzinfo=UTC)
    assert api._next_monday(datetime.datetime(2027, 1, 4, tzinfo=UTC)) == datetime.datetime(2027, 1, 11, tzinfo=UTC)


def test_counts_keep_no_address_or_device_and_go_when_their_day_or_week_ends(client, monkeypatch):
    now = datetime.datetime.now(UTC)
    week = now.strftime("%G-W%V")
    stored = {"old day": {"day": "2000-01-01", "n": 4}, "old week": {"week": "2000-W01", "n": 4}, "this week": {"week": week, "n": 4}}
    monkeypatch.setattr(graph, "run", fake_counts(stored))
    api.count_search("198.51.100.7", "device-one", now)
    assert "this week" in stored and not {"old day", "old week"} & set(stored)
    assert len(stored) == 3 and not any("198.51" in key or "device" in key for key in stored)


def test_reads_are_rate_limited_per_address(client, monkeypatch):
    monkeypatch.setattr(graph, "run", lambda query, **params: [{"documents": 1}])
    monkeypatch.setattr(config, "READ_RATE_PER_MIN", 3)
    ip = {"x-client-ip": "203.0.113.30"}
    assert [call(client, "GET", "/stats", headers=ip).status_code for _ in range(4)] == [200, 200, 200, 429]
    assert call(client, "GET", "/stats", headers=ip).headers["retry-after"] == "60"


def test_health_check_writes_to_the_database_at_most_every_30_seconds(client, monkeypatch):
    asked = []
    monkeypatch.setattr(graph, "run", lambda query, **params: asked.append(query) or [{"ok": 1}])
    monkeypatch.setattr(api, "_health", [float("-inf"), False])
    assert [client.get("/healthz").json()["database"] for _ in range(3)] == [True, True, True]
    assert asked == [graph.HEARTBEAT, graph.FORGET_SEARCH_COUNTS]  # a write, which AuraDB Free counts as activity


def test_a_database_that_cannot_be_reached_is_named_as_the_cause(client, monkeypatch):
    def down(*_, **__):
        raise ServiceUnavailable("Failed to DNS resolve address")

    monkeypatch.setattr(api, "count_search", down)  # the first thing a search asks the graph
    r = call(client, "POST", "/search", {"q": "x"})
    assert r.status_code == 503 and r.json()["code"] == "index_unreachable"
    monkeypatch.setattr(graph, "run", down)
    assert call(client, "GET", "/stats").json()["code"] == "index_unreachable"

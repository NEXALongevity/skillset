"""Data-free Med123 v1 reference application. The only HTTP operation is a scoped read."""
from contextlib import closing
from datetime import date, datetime, timezone
from http import HTTPStatus
import json
import re
import secrets
import sqlite3
import time
from urllib.parse import urlsplit

DIRECTIONS = frozenset(("oncology", "cardio-cerebrovascular", "reproductive", "checkup-longevity",
                        "tcm", "hematology", "orthopedics", "aesthetics"))
TTL = 600
MAX_BODY = 2048
PUBLIC = """SELECT campus, revision, name_zh, name_en, city, city_en, directions, strengths,
                   source_url, verified_on, valid_until, confidence
              FROM listing WHERE state='published' AND cleared=1"""


def label(value, maximum, minimum=1):
    return (isinstance(value, str) and minimum <= len(value) <= maximum and value == value.strip()
            and any(c.isalpha() for c in value) and not re.search(r'\d{7}', value)
            and all(c.isalnum() or c in " .,'&()（）·’-" for c in value))


def unique(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("duplicate key")
    return result


def valid_request(r):
    if not isinstance(r, dict) or r.get("version") != "1" or r.get("locale") not in ("zh", "en"):
        return False
    op = r.get("operation")
    common = {"version", "operation", "locale"}
    if op == "profile":
        return (set(r) == common | {"hospital_id"} and isinstance(r["hospital_id"], str)
                and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{2,79}", r["hospital_id"]) is not None)
    if op not in ("search", "specialty") or set(r) - common - {"city", "query", "direction", "limit"}:
        return False
    if type(r.get("limit")) is not int or not 1 <= r["limit"] <= 3:
        return False
    if ("direction" in r) != (op == "specialty") or not {"city", "query", "direction"}.intersection(r):
        return False
    return (("query" not in r or label(r["query"], 80, 2))
            and ("city" not in r or label(r["city"], 48, 2))
            and ("direction" not in r or (isinstance(r["direction"], str) and r["direction"] in DIRECTIONS)))


def project(row, locale, today):
    """Return only the reviewed fields, ignoring administrative columns."""
    city = (row["city_en"] if locale == "en" else None) or row["city"]
    directions, strengths = (json.loads(row[k]) for k in ("directions", "strengths"))
    source = urlsplit(row["source_url"])
    verified, until = (date.fromisoformat(row[k]) for k in ("verified_on", "valid_until"))
    if not (label(row["name_zh"], 120) and label(city, 48)
            and (row["name_en"] is None or label(row["name_en"], 160))
            and len(directions) <= 8 and all(d in DIRECTIONS for d in directions)
            and len(strengths) <= 8 and all(label(s, 80) for s in strengths)
            and verified <= today and verified <= until
            and source.scheme == "https" and source.hostname and "." in source.hostname
            and not (source.query or source.fragment or source.username or source.password)
            and source.port in (None, 443) and len(row["source_url"]) <= 512):
        raise ValueError("unverified record")
    result = {k: row[k] for k in ("name_zh", "source_url", "verified_on", "valid_until", "confidence")}
    if row["name_en"]:
        result["name_en"] = row["name_en"]
    result.update(city=city, directions=directions, strengths=strengths if today <= until else [])
    return result


def candidates(db, subject, req, now):
    if req["operation"] == "profile":
        rows = db.execute(PUBLIC + """ AND (campus,revision) IN (
            SELECT campus,revision FROM selection WHERE subject=? AND handle=? AND expires>?)""",
                          (subject, req["hospital_id"], now)).fetchall()
        return rows, False
    conditions, params = [], []
    if "city" in req:
        conditions.append("(? = city COLLATE NOCASE OR ? = city_en COLLATE NOCASE)")
        params.extend([req["city"]] * 2)
    if "query" in req:
        conditions.append("(instr(lower(name_zh),lower(?)) OR instr(lower(name_en),lower(?)))")
        params.extend([req["query"]] * 2)
    if "direction" in req:
        conditions.append("EXISTS (SELECT 1 FROM json_each(directions) WHERE value=?)")
        params.append(req["direction"])
    limit = req["limit"]
    rows = db.execute(PUBLIC + " AND " + " AND ".join(conditions)
                      + " ORDER BY name_zh, campus LIMIT ?", [*params, limit + 1]).fetchall()
    return rows[:limit], len(rows) > limit


def handle_for(db, subject, row, now):
    # Handles are random, bound to the caller and never extended by reading an existing selection.
    db.execute("""INSERT OR IGNORE INTO selection(handle,subject,campus,revision,expires)
                  VALUES (?,?,?,?,?)""",
               (secrets.token_hex(20), subject, row["campus"], row["revision"], now + TTL))
    return db.execute("SELECT handle FROM selection WHERE subject=? AND campus=? AND revision=? AND expires>?",
                      (subject, row["campus"], row["revision"], now)).fetchone()["handle"]


def query(path, subject, req):
    """One transaction serializes quota admission, publication checks and handle grants."""
    with closing(sqlite3.connect(path, timeout=2)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN IMMEDIATE")
        now = int(time.time())
        stamp = datetime.fromtimestamp(now, timezone.utc)
        month, minute = stamp.strftime("%Y-%m"), stamp.strftime("%Y-%m-%dT%H:%M")
        policy = db.execute("SELECT * FROM consumer WHERE subject=? AND enabled=1", (subject,)).fetchone()
        if not policy:
            return 403, {}
        db.execute("DELETE FROM usage WHERE subject=? AND window NOT IN (?,?)", (subject, minute, month))
        db.execute("DELETE FROM disclosure WHERE subject=? AND month<>?", (subject, month))
        db.execute("DELETE FROM selection WHERE expires<=?", (now,))
        for window, limit in [(minute, policy["per_minute"]), (month, policy["per_month"])]:
            count = db.execute("SELECT calls FROM usage WHERE subject=? AND window=?", (subject, window)).fetchone()
            if count and count["calls"] >= limit:
                return 429, {}
        db.executemany("""INSERT INTO usage VALUES (?,?,1)
                          ON CONFLICT(subject,window) DO UPDATE SET calls=calls+1""",
                       [(subject, minute), (subject, month)])
        rows, truncated = candidates(db, subject, req, now)
        if req["operation"] == "profile" and len(rows) != 1:
            return 404, {}
        prior = db.execute("SELECT count(*) FROM disclosure WHERE subject=? AND month=?",
                           (subject, month)).fetchone()[0]
        new = [r["campus"] for r in rows if not db.execute(
            "SELECT 1 FROM disclosure WHERE subject=? AND month=? AND campus=?",
            (subject, month, r["campus"])).fetchone()]
        if prior + len(new) > policy["distinct_per_month"]:
            return 429, {}
        items = [project(row, req["locale"], stamp.date()) for row in rows]
        for item, row in zip(items, rows):
            item["id"] = handle_for(db, subject, row, now)
        db.executemany("INSERT INTO disclosure VALUES (?,?,?)", [(subject, month, campus) for campus in new])
        return 200, {"version": "1", "as_of": stamp.date().isoformat(), "truncated": truncated, "results": items}


def application(path, token):
    """WSGI entry point. Supply the path to a dedicated Med123 test projection and a server secret."""
    if not token or len(token) < 32 or not token.isascii() or any(c.isspace() for c in token):
        raise ValueError("configure a dedicated service credential")
    expected = ("Bearer " + token).encode()

    def dispatch(env):
        if env.get("PATH_INFO") != "/v1/query" or env.get("QUERY_STRING"):
            return 404, {}
        if env.get("REQUEST_METHOD") != "POST":
            return 405, {}
        if not secrets.compare_digest(env.get("HTTP_AUTHORIZATION", "").encode(), expected):
            return 401, {}
        subject = env.get("HTTP_X_MED123_CONSUMER", "")
        if not re.fullmatch(r"[a-f0-9]{64}", subject):
            return 403, {}
        if env.get("CONTENT_TYPE", "").partition(";")[0].strip().lower() != "application/json":
            return 415, {}
        try:
            length = int(env.get("CONTENT_LENGTH") or 0)
            if not 0 < length <= MAX_BODY:
                return 413, {}
            raw = env["wsgi.input"].read(length)
            req = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
            if len(raw) != length or not valid_request(req):
                return 400, {}
        except (ValueError, RecursionError):
            return 400, {}
        return query(path, subject, req)

    def serve(env, start_response):
        try:
            status, payload = dispatch(env)
            body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()
            if len(body) > 32768:
                status, body = 503, b"{}"
        except (sqlite3.Error, ValueError, TypeError, KeyError, OSError, RecursionError):
            status, body = 503, b"{}"
        start_response(f"{status} {HTTPStatus(status).phrase}",
                       [("Content-Type", "application/json"), ("Cache-Control", "no-store"),
                        ("Content-Length", str(len(body)))])
        return [body]
    return serve

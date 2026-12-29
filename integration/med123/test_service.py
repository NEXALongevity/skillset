"""No network or production configuration needed."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import io
import json
from pathlib import Path
import secrets
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from fixtures import CLIENTS, seed, subject
import service


class ServiceTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "test.db"
        seed(self.path)
        self.token = secrets.token_urlsafe(32)
        self.app = service.application(self.path, self.token)
        self.search = {"version": "1", "operation": "search", "locale": "zh", "city": "示例市", "limit": 1}
        self.subject = subject(CLIENTS[0])

    def edit(self, sql, args=()):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute(sql, args)

    def send(self, request=None, raw=None, **overrides):
        if raw is None:
            raw = json.dumps(self.search if request is None else request).encode()
        env = {"PATH_INFO": "/v1/query", "REQUEST_METHOD": "POST", "CONTENT_TYPE": "application/json",
               "CONTENT_LENGTH": str(len(raw)), "wsgi.input": io.BytesIO(raw),
               "HTTP_AUTHORIZATION": "Bearer " + self.token, "HTTP_X_MED123_CONSUMER": self.subject,
               **overrides}
        status = []

        def start(code, headers):
            status.append(int(code.split()[0]))
            self.assertEqual(dict(headers)["Cache-Control"], "no-store")

        content = b"".join(self.app(env, start))
        if status[0] != 200:
            self.assertEqual(content, b"{}")
        return status[0], json.loads(content)

    def profile(self):
        row = self.send()[1]["results"][0]
        self.assertEqual(row["name_zh"], "示例医院东区")
        self.assertNotIn("campus", row)
        return {"version": "1", "operation": "profile", "locale": "zh", "hospital_id": row["id"]}

    def test_permissions_and_wrong_routes(self):
        for kw, expected in [
            ({"HTTP_AUTHORIZATION": ""}, 401), ({"HTTP_X_MED123_CONSUMER": "0" * 64}, 403),
            ({"PATH_INFO": "/v1/export"}, 404), ({"QUERY_STRING": "cursor=1"}, 404),
            ({"CONTENT_TYPE": "text/plain"}, 415), ({"REQUEST_METHOD": "GET"}, 405),
            ({"raw": b"x" * 2049}, 413), ({"raw": b'{"version":"1","version":"1"}'}, 400),
        ]:
            self.assertEqual(self.send(**kw)[0], expected)
        self.edit("UPDATE consumer SET enabled=0")
        self.assertEqual(self.send()[0], 403)
        with self.assertRaises(ValueError):
            service.application(self.path, "")

    def test_filters_and_projection(self):
        for change in [
            {"limit": 4}, {"limit": True}, {"query": "*"}, {"query": "a@example.org"},
            {"city": " "}, {"locale": "fr"}, {"page": 1}, {"patient": "private"},
            {"operation": "specialty"}, {"direction": "oncology"}, {"version": 1},
            {"operation": "specialty", "direction": ["oncology", "tcm"]},
        ]:
            self.assertEqual(self.send(self.search | change)[0], 400)
        self.assertEqual(self.send([])[0], 400)
        self.assertEqual(self.send({k: v for k, v in self.search.items() if k != "city"})[0], 400)
        data = self.send(self.search | {"operation": "specialty", "direction": "oncology", "limit": 3})[1]
        self.assertEqual(len(data["results"]), 2)
        self.assertFalse(data["truncated"])
        self.assertEqual(self.send(self.search | {"query": "EXAMPLE HOSPITAL 2"})[1]["results"][0]["name_zh"],
                         "示例医院西区")
        self.assertFalse(self.send(self.search | {"city": "其他市"})[1]["results"])

    def test_profile_lifetime_and_account_boundary(self):
        with patch.object(service.time, "time", return_value=1800000000):
            req = self.profile()
            self.assertEqual(self.send(req)[0], 200)
            self.assertEqual(self.send(req, HTTP_X_MED123_CONSUMER=subject(CLIENTS[1]))[0], 404)
            self.assertEqual(self.send(req | {"hospital_id": "unknown"})[0], 404)
            self.assertEqual(self.send(req | {"city": "示例市"})[0], 400)
        with patch.object(service.time, "time", return_value=1800000000 + service.TTL):
            self.assertEqual(self.send(req)[0], 404)
            self.assertNotEqual(self.profile()["hospital_id"], req["hospital_id"])

    def test_withdrawal_and_republication(self):
        req = self.profile()
        self.edit("UPDATE listing SET state='withdrawn' WHERE campus=1")
        self.assertEqual(self.send(req)[0], 404)
        self.assertFalse(self.send(self.search | {"query": "示例医院东区"})[1]["results"])
        self.edit("UPDATE listing SET state='published', revision=2 WHERE campus=1")
        self.assertEqual(self.send(req)[0], 404)
        new = self.profile()
        self.assertNotEqual(new["hospital_id"], req["hospital_id"])
        self.edit("UPDATE listing SET cleared=0 WHERE campus=1")
        self.assertEqual(self.send(new)[0], 404)

    def test_quota_is_atomic_across_connections(self):
        self.edit("UPDATE consumer SET per_month=3")
        with ThreadPoolExecutor(max_workers=8) as pool:
            statuses = list(pool.map(lambda _: self.send()[0], range(16)))
        self.assertEqual(sorted(statuses), [200] * 3 + [429] * 13)
        self.assertEqual(self.send(HTTP_X_MED123_CONSUMER=subject(CLIENTS[1]))[0], 200)

    def test_distinct_campus_budget(self):
        self.edit("UPDATE consumer SET distinct_per_month=1")
        self.assertEqual(self.send(self.search | {"limit": 3})[0], 429)
        req = self.profile()
        self.assertEqual(self.send(req)[0], 200)
        self.assertEqual(self.send(self.search | {"query": "示例医院西区"})[0], 429)

    def test_minute_resets_independently(self):
        self.edit("UPDATE consumer SET per_minute=1,per_month=2")
        with patch.object(service.time, "time", return_value=1800000000):
            self.assertEqual(self.send()[0], 200)
            self.assertEqual(self.send()[0], 429)
        with patch.object(service.time, "time", return_value=1800000060):
            self.assertEqual(self.send()[0], 200)
        with patch.object(service.time, "time", return_value=1800000120):
            self.assertEqual(self.send()[0], 429)
        with patch.object(service.time, "time", return_value=1803000000):
            self.assertEqual(self.send()[0], 200)

    def test_missing_evidence_and_storage_error(self):
        self.edit("UPDATE listing SET source_url='' WHERE campus=1")
        self.assertEqual(self.send()[0], 503)
        self.edit("DROP TABLE usage")
        self.assertEqual(self.send()[0], 503)


if __name__ == "__main__":
    unittest.main()

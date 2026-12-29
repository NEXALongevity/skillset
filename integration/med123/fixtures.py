"""Temporary synthetic data used by the two integration checks."""
import hashlib
from pathlib import Path
import sqlite3
from contextlib import closing

ROOT = Path(__file__).resolve().parent
CLIENTS = ("example-client-a", "example-client-b")


def subject(client):
    return hashlib.sha256(("med123:" + client).encode()).hexdigest()


def seed(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
        db.executemany("INSERT INTO consumer VALUES (?,1,50,100,12)", [(subject(c),) for c in CLIENTS])
        for i, (suffix, state, cleared, direction) in enumerate([
            ("东区", "published", 1, "oncology"), ("西区", "published", 1, "oncology"),
            ("北区", "published", 1, "tcm"), ("南区", "published", 1, "orthopedics"),
            ("草稿", "draft", 1, "oncology"), ("撤回", "withdrawn", 1, "oncology"),
            ("未开放", "published", 0, "oncology"),
        ], 1):
            db.execute("INSERT INTO listing VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                i, 1, state, cleared, "示例医院" + suffix, f"Example Hospital {i}", "示例市", "Example City",
                '["' + direction + '"]', '["示例学科"]', f"https://example.org/fictional/{i}",
                "2020-01-01", "2021-01-01" if i == 3 else "2099-12-31", "medium"))

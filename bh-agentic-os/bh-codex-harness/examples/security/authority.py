"""Offline fixture. The trusted actor is supplied by the test, never the request."""
import json
import os
import sqlite3
import sys
import tempfile
from contextlib import closing
from pathlib import Path


def grant(db, actor, requested):
    if actor != requested:
        return "denied"
    with db:
        change = db.execute("INSERT INTO ledger VALUES (?, 'welcome', 10) "
                            "ON CONFLICT(account, reward) DO NOTHING", (actor,))
    return "granted" if change.rowcount == 1 else "duplicate"


def rows(db):
    return db.execute("SELECT account, reward, amount FROM ledger").fetchall()


def exercise():
    with tempfile.TemporaryDirectory() as tmp:
        store = Path(tmp) / "ledger.db"
        with closing(sqlite3.connect(store)) as db:
            db.execute("CREATE TABLE ledger(account TEXT, reward TEXT, amount INTEGER, "
                       "PRIMARY KEY(account, reward))")
            if grant(db, "alice", "bob") != "denied" or rows(db):
                return []
            if grant(db, "alice", "alice") != "granted":
                return []
        for _ in range(3):
            with closing(sqlite3.connect(store)) as db:
                if grant(db, "alice", "alice") != "duplicate":
                    return []
        with closing(sqlite3.connect(store)) as db:
            if rows(db) != [("alice", "welcome", 10)]:
                return []
    return ["cross-account-denied", "durable-once"]


def main():
    try:
        observations = exercise()
        body = json.dumps({"observations": observations})
        if "BH_RESULT" in os.environ:
            result = Path(os.environ["BH_RESULT"])
            if result != Path(os.environ["BH_RUN"]) / "result":
                return 2
            with result.open("x", encoding="utf8") as out:
                out.write(body)
        else:
            print(body)
        return 0 if observations else 1
    except (OSError, sqlite3.Error, KeyError):
        return 3


if __name__ == "__main__":
    sys.exit(main())

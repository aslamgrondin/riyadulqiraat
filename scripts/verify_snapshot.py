"""Validate a clean public checkout or a freshly unpacked distribution offline."""
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from riyadul_qiraat.core import build, digest, read, require, validate


def check_db(conn, expected):
    conn.row_factory = sqlite3.Row
    require(not conn.execute("PRAGMA foreign_key_check").fetchall(), "Relations SQLite")
    require(conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok", "Intégrité SQLite")
    for table, field in (("quran_words", "original"), ("book_passages", "local_text")):
        require(not conn.execute(f"SELECT count({field}) FROM {table}").fetchone()[0], "Corps privé")
    require(validate(conn) == validate(expected), "Projection incohérente")
    for table in ("variant_attributions", "quran_words", "book_passages", "reading_variants", "general_mentions", "local_combinations", "combination_members"):
        def rows(db):
            return sorted(tuple(row) for row in db.execute(f"SELECT * FROM {table}"))
        require(rows(conn) == rows(expected), table)


def main():
    for name, value in read("sources/manifest.json")["sha256"].items():
        require(digest(root/name) == value, name)
    expected = build()
    stats = validate(expected)
    if (root/"BUILD.json").exists():
        hashes = {}
        for line in (root/"SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
            sha, name = line.split("  ", 1)
            path = (root/name).resolve()
            require(name not in hashes and path.is_relative_to(root) and digest(path) == sha, name)
            hashes[name] = sha
        require(set(read("sources/release-files.json")) <= hashes.keys(), "Fichier de diffusion absent")
        require({"BUILD.json", "sources/release-files.json", "exports/public-safe/riyadul.sql",
                 "exports/public-safe/riyadul.sqlite"} <= hashes.keys(), "Transfert incomplet")
        info = read("BUILD.json")
        require(info["profile"] == "public-safe" and info["stats"] == stats, "BUILD.json")
        base = root/"exports/public-safe"
        db = sqlite3.connect(":memory:")
        db.executescript((base/"riyadul.sql").read_text(encoding="utf-8"))
        check_db(db, expected)
        db = sqlite3.connect(":memory:")
        db.deserialize((base/"riyadul.sqlite").read_bytes())
        check_db(db, expected)
        print("SHA-256, SQL, SQLite OK", len(hashes), info["commit"])
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main()

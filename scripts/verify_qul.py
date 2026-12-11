"""Vérification indépendante et hors ligne du ZIP QUL et de la base local-full.

Lancer depuis le dépôt avec python scripts/verify_qul.py après chaque reconstruction.
Seuls des compteurs, des empreintes et des codes de diagnostic sont affichés.
"""
from collections import defaultdict
from contextlib import closing
from hashlib import md5, sha256
from io import BytesIO
import json
from pathlib import Path
import sqlite3
import sys
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "sources"
PRIVATE = SOURCES / "private"
DATABASE = PRIVATE / "exports" / "riyadul.sqlite"
# Révision KFGQPC Hafs mot à mot du 28 mai 2025, téléchargement QUL 816.
# MD5 catalogue. Les deux SHA-256 sont épinglés au premier import local.
MD5 = "e9e35d01340bd554a943a3fac11253fa"
ZIP_SHA = "ef5d389e8e1fcc0babfdc4f5d8c301e5951041c504bf9f7b1932f21ba33d8af2"
JSON_SHA = "f366269234e24f322146c043fe5fbf0132990613a94aff4b3f23847f45793ea7"


class AuditError(Exception):
    """Le message est un code fixe. N'y inclure aucun contenu de source."""


def check(ok, code):
    if not ok:
        raise AuditError(code)


def unique(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs), "duplicate_json_key")
    return obj


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)


def read_source(meta, receipt):
    for record in (meta, receipt):
        check(record["resource_id"] == "kfgqpc-hafs-script-word-by-word", "resource")
        check(record["md5"] == MD5 and record["sha256"] == ZIP_SHA, "catalogue_digest")
    raw = (PRIVATE / "qul" / (ZIP_SHA + ".raw")).read_bytes()
    check(len(raw) == receipt["byte_count"], "archive_length")
    check(sha256(raw).hexdigest() == ZIP_SHA, "archive_sha256")
    check(md5(raw, usedforsecurity=False).hexdigest() == MD5, "archive_md5")
    with ZipFile(BytesIO(raw)) as z:
        entries = [info for info in z.infolist() if not info.is_dir()]
        check(len(entries) == 1 and entries[0].filename.lower().endswith(".json"), "zip_layout")
        payload = z.read(entries[0])  # Contrôle CRC, aucune extraction sur disque.
    check(sha256(payload).hexdigest() == receipt["json_sha256"] == JSON_SHA, "json_sha256")
    return decode(payload.decode("utf-8-sig"))


def pilot_range(meta):
    # The next verse supplies only its first word when a join crosses the cut.
    end = tuple(map(int, meta["lexical_coverage_through"].split(":")))
    check(len(end) == 2 and min(end) > 0, "pilot_end")
    edge = meta["junction_only"]
    check(edge in ([], [f"{end[0]}:{end[1] + 1}:1"]), "junction_location")
    return end, set(edge)


def audit_rows(db, source, meta, receipt):
    pilot = set(meta["verified_locations"])
    check(len(pilot) == len(meta["verified_locations"]) > 0, "pilot_duplicates")
    ayahs = set(meta["location_sources"])
    check({loc.rsplit(":", 1)[0] for loc in pilot} == ayahs, "pilot_ayahs")
    end, edge = pilot_range(meta)
    check(meta["lexical_coverage_through"] in ayahs, "missing_end_verse")
    found = []
    counts = dict(surahs=0, ayahs=0, locations=0, words=0, markers=0, unknown=0)
    # Contrôle dans l'ordre numérique de SQLite, indépendamment de l'ordre du JSON.
    sql = """SELECT location, surah, ayah, position, CAST(original AS BLOB), kind
             FROM quran_words ORDER BY surah, ayah, position"""
    last_s = last_a = last_w = 0
    ended = True
    for ordinal, (loc, s, a, w, raw_text, kind) in enumerate(db.execute(sql), 1):
        check(loc == f"{s}:{a}:{w}" and loc in source, "sqlite_location")
        obj = source.pop(loc)
        check(obj["location"] == loc and type(obj["id"]) is int and obj["id"] == ordinal, "raw_id")
        check([str(obj[k]) for k in ("surah", "ayah", "word")] == loc.split(":"), "raw_position")
        check(raw_text == obj["text"].encode("utf-8"), "original_utf8")
        if s != last_s:
            check(s == last_s + 1 and a == 1, "surah_sequence")
            counts["surahs"] += 1
        if (s, a) != (last_s, last_a):
            check(ended and (s != last_s or a == last_a + 1), "ayah_sequence")
            counts["ayahs"] += 1
            last_w, ended = 0, False
        check(not ended and w == last_w + 1, "word_sequence")
        if obj["text"].isdecimal():
            check(kind == "marker" and w > 1 and int(obj["text"]) == a, "verse_marker")
            counts["markers"] += 1
            ended = True
        else:
            check(kind == "word" and any(c.isalpha() for c in obj["text"]), "lexical_kind")
            counts["words"] += 1
            if (s, a) <= end or loc in edge:
                found.append(loc)
        counts["locations"] += 1
        last_s, last_a, last_w = s, a, w
    check(ended and not source, "missing_rows_or_final_marker")
    check(counts["surahs"] == 114 and counts["markers"] == counts["ayahs"], "corpus_extent")
    check(all(receipt[k] == v for k, v in counts.items()), "receipt_counts")
    check(meta["verified_locations"] == found and edge <= pilot, "pilot_locations")
    check(db.execute("SELECT COUNT(*) FROM coverage").fetchone()[0] == counts["locations"], "coverage")
    return counts | {"pilot_ayahs": len(ayahs), "pilot_words": len(pilot),
                     "complete_lexical_ayahs": len(ayahs) - len(edge), "junction_words": len(edge)}


def audit_anchors(db, meta):
    """Contrôler aussi les liens du pilote pour détecter une base périmée."""
    expected, actual = {}, defaultdict(list)
    for path in sorted((ROOT / "data" / "canonical").glob("budur-*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = decode(line)
                check(row["id"] not in expected, "duplicate_passage")
                expected[row["id"]] = row["words"]
    check(expected and set(expected) == {x[0] for x in db.execute("SELECT id FROM quran_anchors")},
          "stale_passages")
    pilot = set(meta["verified_locations"])
    for loc in meta["junction_only"]:
        preceding = meta["verified_locations"][-2]
        check(preceding.rsplit(":", 1)[0] == meta["lexical_coverage_through"], "wrong_previous_word")
        links = [words for words in expected.values() if loc in words]
        check(links and all(words == [preceding, loc] for words in links), "junction_anchors")
    anchored = set()
    for pid, rank, loc in db.execute("SELECT anchor_id,rank,location FROM anchor_members ORDER BY anchor_id,rank"):
        check(loc in pilot and rank == len(actual[pid]), "anchor_member")
        actual[pid].append(loc)
        anchored.add(loc)
    check(all(actual[pid] == words for pid, words in expected.items()), "stale_anchor")
    return {"passages": len(expected), "anchored_words": len(anchored)}


def audit():
    meta = decode((SOURCES / "qul.json").read_bytes())
    receipt = decode((PRIVATE / "qul" / "current.json").read_bytes())
    source = read_source(meta, receipt)
    with closing(sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        check(db.execute("PRAGMA encoding").fetchone() == ("UTF-8",), "sqlite_encoding")
        check(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "sqlite_integrity")
        check(db.execute("PRAGMA foreign_key_check").fetchone() is None, "foreign_keys")
        record = db.execute("SELECT detail FROM import_runs WHERE id='qul'").fetchone()
        check(record and decode(record[0]) == receipt, "sqlite_import_receipt")
        result = audit_rows(db, source, meta, receipt)
        result.update(audit_anchors(db, meta))
    return {"ok": True, **result, "archive_md5": MD5, "archive_sha256": ZIP_SHA,
            "json_sha256": JSON_SHA, "sqlite_sha256": sha256(DATABASE.read_bytes()).hexdigest()}


if __name__ == "__main__":
    try:
        print(json.dumps(audit(), sort_keys=True))
    except Exception as exc:
        # Les erreurs de décodage ou de système peuvent contenir du texte privé.
        error = str(exc) if isinstance(exc, AuditError) else type(exc).__name__
        print(json.dumps({"ok": False, "error": error}), file=sys.stderr)
        sys.exit(1)

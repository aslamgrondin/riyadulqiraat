"""Données purement synthétiques. Aucun mot du corpus n'est distribué."""
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from riyadul_qiraat import qul


def simulated_data(size=114):
    data = {}
    for number in range(1, size + 1):
        for word, text in [(1, "تَـجْرِبَةٌ"), (2, "۝١")]:
            loc = f"{number}:1:{word}"
            data[loc] = {"id": (number - 1) * 2 + word, "surah": str(number),
                         "ayah": "1", "word": str(word), "text": text, "location": loc}
    return data


def archive(data):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("simulation.json", json.dumps(data, ensure_ascii=False).encode())
    return buf.getvalue()


class TestQUL(unittest.TestCase):
    def test_pilot_references(self):
        manifest = qul._manifest()
        words = manifest["verified_locations"]
        self.assertIn("1:4:1", words)
        self.assertIn("2:6:6", words)
        self.assertIn("2:10:12", words)
        self.assertIn("2:25:34", words)
        self.assertEqual(len(words),3813)
        self.assertIn("2:59:18", words)
        self.assertIn("2:74:37", words)
        self.assertIn("2:91:30", words)
        self.assertIn("2:105:25", words)
        self.assertIn("2:106:1", words)
        self.assertIn("2:123:18", words)
        self.assertIn("2:124:1", words)
        self.assertIn("2:141:15", words)
        self.assertIn("2:142:1", words)
        self.assertIn("2:157:9", words)
        self.assertIn("2:158:1", words)
        self.assertIn("2:176:14", words)
        self.assertIn("2:177:1", words)
        self.assertIn("2:188:17", words)
        self.assertIn("2:189:1", words)
        self.assertIn("2:202:8", words)
        self.assertNotIn("2:203:1", words)
        self.assertEqual(len(words), len(set(words)))
        self.assertTrue(all(qul.LOCATION.fullmatch(w) for w in words))
        self.assertEqual({w.rsplit(":", 1)[0] for w in words}, set(manifest["location_sources"]))
        self.assertFalse(manifest["redistribute_text"])

    def test_explicit_boundary_scope(self):
        from scripts.verify_qul import pilot_range, AuditError
        meta = qul._manifest()
        end, extra = pilot_range(meta)
        words = meta["verified_locations"]
        self.assertEqual([w for w in words if tuple(map(int, w.split(":")[:2])) > end],
                         meta["junction_only"])
        self.assertEqual(extra, set(meta["junction_only"]))
        for edge in (["2:106:2"], ["2:106:1", "2:106:2"], ["2:105:1"]):
            with self.assertRaises(AuditError):
                pilot_range({"lexical_coverage_through": "2:105", "junction_only": edge})

    def test_full_roundtrip_simulation(self):
        raw = archive(simulated_data())
        manifest = {**qul._manifest(), "verified_locations": ["1:1:1"],
                    "md5": hashlib.md5(raw, usedforsecurity=False).hexdigest(),
                    "sha256": hashlib.sha256(raw).hexdigest()}
        with tempfile.TemporaryDirectory() as td, patch.object(qul, "_manifest", return_value=manifest):
            path = Path(td) / "simulation.zip"
            path.write_bytes(raw)
            private = Path(td) / "private"
            self.assertEqual(list(qul.iter_installed(private)), [])
            dry = qul.import_qul(path, dry_run=True, private_dir=private)
            self.assertFalse(private.exists())
            self.assertEqual(dry["markers"], 114)
            self.assertEqual(dry["words"], 114)
            report = qul.import_qul(path, private_dir=private)
            self.assertEqual(report["locations"], 228)
            self.assertEqual(report["unknown"], 0)
            rows = list(qul.iter_installed(private))
            self.assertEqual(rows[0], ("1:1:1", "تَـجْرِبَةٌ", "word"))
            self.assertEqual(rows[-1], ("114:1:2", "۝١", "marker"))
            self.assertEqual(rows[18][0], "10:1:1")
            qul.import_qul(path, private_dir=private)
            self.assertEqual(len(list(private.glob("*.raw"))), 1)
            saved = private / (report["sha256"] + ".raw")
            self.assertEqual(saved.read_bytes(), raw)
            saved.write_bytes(b"corruption")
            with self.assertRaisesRegex(ValueError, "MD5"):
                list(qul.iter_installed(private))
            with self.assertRaisesRegex(ValueError, "altéré"):
                qul.import_qul(path, private_dir=private)

    def test_reject_other_resource(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "untrusted.json"
            path.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "MD5"):
                qul.import_qul(path, private_dir=Path(td) / "private")
            self.assertFalse((Path(td) / "private").exists())

    def test_duplicate_fields_and_invalid_words(self):
        with self.assertRaisesRegex(ValueError, "dupliquée"):
            qul._parse(b'{"1:1:1":{},"1:1:1":{}}')
        for field, value in (("id", 1), ("word", "3"), ("location", "1:2:1"),
                             ("surah", 2), ("text", ""), ("text", "۝٢")):
            data = simulated_data(1)
            data["1:1:2"][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                qul._parse(json.dumps(data).encode())

    def test_incomplete_and_discontinuous(self):
        pilot = {"verified_locations": []}
        for missing in ("2:1:1", "114:1:1"):
            data = simulated_data()
            del data[missing]
            with self.assertRaises(ValueError):
                qul._check(qul._parse(json.dumps(data).encode()), pilot)
        with self.assertRaisesRegex(ValueError, "incomplet"):
            qul._check(qul._parse(json.dumps(simulated_data(113)).encode()), pilot)
        with self.assertRaisesRegex(ValueError, "témoins"):
            qul._check(qul._parse(json.dumps(simulated_data()).encode()), {"verified_locations": ["1:1:2"]})

    def test_marker_and_unclassified_are_preserved(self):
        data = simulated_data(1)
        data["1:1:2"]["text"] = "☐"
        self.assertEqual(qul._parse(json.dumps(data).encode())[-1][-1], "unknown")
        data["1:1:2"]["text"] = "١"
        self.assertEqual(qul._parse(json.dumps(data).encode())[-1][-1], "marker")

    def test_search_only(self):
        original = "أَسْـمَاءٌ"
        self.assertEqual(qul.search_key(original, 0), original)
        self.assertEqual(qul.search_key(original), "أسماء")
        self.assertEqual(qul.search_key(original, 2), "اسماء")
        with self.assertRaises(ValueError):
            qul.search_key(original, 99)

    def test_zip_entry_count(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("un.json", "{}")
            z.writestr("deux.json", "{}")
        with self.assertRaisesRegex(ValueError, "exactement"):
            qul._unpack(buf.getvalue())

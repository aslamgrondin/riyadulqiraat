import json
import sqlite3
import unittest
from riyadul_qiraat.core import build, query, validate
from riyadul_qiraat.__main__ import exports, public_package
import io
import zipfile


class Pilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = build()

    def test_reference(self):
        self.assertGreaterEqual(validate(self.db)["reference_comparisons"],159)

    def test_absence(self):
        self.assertEqual(query(self.db,word="1:1:4")["coverage_status"],"not_processed")
        self.assertEqual(query(self.db,word="9:1:1")["coverage_status"],"outside_pilot")
        self.assertEqual(query(self.db,word="2:4:2",mode="mentions")["total"],0)

    def test_no_cross_product(self):
        self.assertEqual(query(self.db,word="2:6:6",reader="warsh-an-nafi",all_ops=["tashil.2","ibdal.2"])["total"],0)
        self.assertEqual(query(self.db,word="2:6:6",category="hamza.double",all_ops=["tahqiq.1","tashil.2"],exclude=["idkhal"])["total"],4)

    def test_exports(self):
        result=exports(self.db)
        copy=sqlite3.connect(":memory:")
        copy.row_factory=sqlite3.Row
        copy.deserialize(result["riyadul.sqlite"])
        self.assertEqual(validate(copy),validate(self.db))
        other=sqlite3.connect(":memory:")
        other.row_factory=sqlite3.Row
        other.executescript(result["riyadul.sql"].decode())
        self.assertFalse(other.execute("PRAGMA foreign_key_check").fetchall())
        self.assertEqual(validate(other),validate(self.db))
        self.assertIn("b3-fihi",json.loads(result["word_locations.json"])["2:2:6"])
        self.assertEqual(copy.execute("SELECT count(original) FROM quran_words").fetchone()[0],0)

    def test_safe_package(self):
        b=public_package(self.db,validate(self.db))
        with zipfile.ZipFile(io.BytesIO(b)) as archive:
            self.assertIsNone(archive.testzip())
            self.assertFalse(any("private/" in p or ".git/" in p for p in archive.namelist()))
            self.assertIn("exports/public-safe/riyadul.sqlite",archive.namelist())

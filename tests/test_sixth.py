"""Sixth rubʿ and transparent comparisons between two transmissions."""
import json
import shutil
import subprocess
import unittest

from riyadul_qiraat.core import ROOT, build, query, _lookup, read
from riyadul_qiraat.compare import compare


class SixthQuarter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = build()
        cls.cache = _lookup(cls.db)
        cls.addClassCleanup(cls.db.close)

    def find(self, word, reader=None, **options):
        return query(self.db, word=word, reader=reader, _cache=self.cache, **options)

    def test_reference_cases(self):
        fixture = read("tests/reference_012.json")
        self.assertEqual(len(fixture["cases"]), 450)
        self.assertEqual([c["id"] for c in fixture["cases"]], [p["test"] for p in fixture["checks"]])
        for case, probe in zip(fixture["cases"], fixture["checks"]):
            opts = {k: case[k] for k in ("word", "reader", "context")}
            self.assertTrue(all(v == probe[k] for k, v in opts.items()))
            found = self.find(passage=probe["passage"], **opts)["associations"]
            self.assertEqual([r["variant_id"] for r in found], probe["expected"], probe["test"])

    def test_cross_quarter(self):
        for word in ("2:105:25", "2:106:1"):
            opts = dict(reader="susi-an-abu-amr", passage="b12d-azim")
            wasl = self.find(word, context="wasl", **opts)["associations"]
            self.assertEqual([r["words"] for r in wasl], [["2:105:25", "2:106:1"]])
            self.assertEqual(wasl[0]["ops"], ["idgham"])
            self.assertEqual(self.find(word, context="waqf", **opts)["total"], 0)
        end = self.find("2:105:25")
        self.assertEqual([p["id"] for p in end["unattributed_passages"]], ["b12c-rub-end"])
        self.assertFalse(self.find("2:106:1")["unattributed_passages"])

    def test_derived_cases(self):
        for word, reader, count in (("2:98:7", "khalaf-an-hamza", 2),
                                    ("2:98:7", "shuba-an-asim", 1)):
            for mode in ("mentions", "references", "all"):
                rows = self.find(word, reader, context="waqf", mode=mode)["associations"]
                self.assertEqual(len(rows), count if mode == "all" else 0)
                self.assertTrue(all(r["kind"] == "general_rule_application" for r in rows))
        for reader in read("tests/inventory.json")["readers"]:
            options = dict(reader=reader, passage="b12c-an-yunazzala")
            for word in ("2:105:10", "2:105:11"):
                rows = self.find(word, context="wasl", **options)["associations"]
                expected = "no_ghunna" if reader == "khalaf-an-hamza" else "ghunna"
                self.assertEqual([r["ops"] for r in rows], [["idgham", expected]])
                self.assertFalse(self.find(word, context="waqf", **options)["total"])
                self.assertFalse(self.find(word, mode="references", **options)["total"])

    def test_no_synthetic_pairing(self):
        for who in ("khalaf-an-hamza", "khallad-an-hamza", "hisham-an-ibn-amir"):
            opts = dict(reader=who, context="waqf")
            for pair in (("rawm", "tafkhim"), ("sukun", "tarqiq")):
                self.assertFalse(self.find("2:102:41", all_ops=pair, **opts)["total"])
            self.assertEqual(self.find("2:102:41", all_ops=["naql", "hadhf"], **opts)["total"], 2)
        for word in ("2:102:11", "2:102:12"):
            self.assertEqual(self.find(word, context="wasl", all_ops=["kasra.nun", "raf.shayatin"])["total"], 8)
            self.assertFalse(self.find(word, context="wasl", all_ops=["tashdid.nun", "raf.shayatin"])["total"])
        self.assertFalse(self.find("2:102:4", passage="b12b-lakin-shayatin")["total"])
        self.assertFalse(self.find("2:102:15", category="imala.nas")["total"])

    def test_comparison(self):
        opts = dict(reader="ruways-an-yaqub", word="2:93:17")
        for ctx, status in (("wasl", "different_ops"), ("waqf", "same_ops")):
            result = compare(self.db, context=ctx, **opts)
            self.assertEqual(result["against"], "hafs-an-asim")
            self.assertEqual([r["comparison"] for r in result["items"]], [status])
        items = compare(self.db, word="2:93:22", context="wasl",
                        reader="duri-an-abu-amr", against="susi-an-abu-amr")["items"]
        self.assertEqual(items[0]["comparison"], "overlapping_ops")
        self.assertEqual(items[0]["left"][1]["facets"]["estimated_fraction"], "2/3")
        self.assertEqual(len(items[0]["right"]), 1)

    def test_no_comparison_from_absence(self):
        for who in ("warsh-an-nafi", "qalun-an-nafi"):
            rows = compare(self.db, word="2:96:23", reader=who, context="wasl")["items"]
            self.assertEqual([r["comparison"] for r in rows], ["insufficient_evidence"])
        self.assertEqual(compare(self.db, word="2:98:7", reader="shuba-an-asim", mode="mentions",
                                 context="wasl")["items"], [])
        for who in ("hamza", "all", "hafs-an-asim", "unknown"):
            with self.assertRaises(ValueError):
                compare(self.db, word="2:96:23", reader=who, context="wasl")
        with self.assertRaises(ValueError):
            compare(self.db, word="2:96:23", reader="warsh-an-nafi", context="both")

    @unittest.skipUnless(shutil.which("node"), "JavaScript runtime not installed")
    def test_compare_engines(self):
        for word, who, ctx in (("2:93:17", "ruways-an-yaqub", "waqf"),
                               ("2:97:5", "shuba-an-asim", "wasl"),
                               ("2:98:7", "khalaf-an-hamza", "waqf"),
                               ("2:102:41", "hisham-an-ibn-amir", "waqf"),
                               ("2:105:11", "khalaf-an-hamza", "wasl")):
            opts = dict(word=word, reader=who, context=ctx)
            js = subprocess.check_output(["node", "scripts/query.cjs", "compare", json.dumps(opts)], cwd=ROOT)
            self.assertEqual(json.loads(js), compare(self.db, **opts), word)

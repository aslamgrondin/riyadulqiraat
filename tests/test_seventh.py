"""Seventh rubʿ, conditional readings and inherited cases."""
import unittest

from riyadul_qiraat.core import build, query, _lookup, read
from riyadul_qiraat.context import combinations


class SeventhQuarter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = build()
        cls.cache = _lookup(cls.db)
        cls.addClassCleanup(cls.db.close)

    def find(self, word, reader=None, **options):
        return query(self.db, word=word, reader=reader, _cache=self.cache, **options)

    def test_reference_cases(self):
        fixture = read("tests/reference_013.json")
        self.assertEqual(len(fixture["cases"]), 487)
        self.assertEqual([c["id"] for c in fixture["cases"]], [p["test"] for p in fixture["checks"]])
        for case, probe in zip(fixture["cases"], fixture["checks"]):
            opts = {k: case[k] for k in ("word", "reader", "context")}
            self.assertTrue(all(v == probe[k] for k, v in opts.items()))
            found = self.find(passage=probe["passage"], **opts)["associations"]
            self.assertEqual([r["variant_id"] for r in found], probe["expected"], probe["test"])

    def test_joined_warsh(self):
        reader = "warsh-an-nafi"
        for scope, pid, fields, pairs in (
            ("2:106:4+18", "b13a-badal-lin", ("badal_harakat", "lin_harakat"),
             [(2, 4), (4, 4), (6, 4), (6, 6)]),
            ("2:114:24+28", "b13c-dunya-badal", ("method", "harakat"),
             [("fath", 2), ("fath", 6), ("taqlil", 4), ("taqlil", 6)]),
        ):
            a, end = scope.split("+")
            b = a.rsplit(":", 1)[0] + ":" + end
            paths = combinations(self.db, reader, scope)
            self.assertCountEqual([p["variants"] for p in paths], [[pid+".v"+str(i)] for i in range(1, 5)])
            for word, when in ((a, "wasl"), (b, "wasl"), (a, "waqf"), (b, "waqf"), (b, "ibtida")):
                rows = self.find(word, reader, context=when, passage=pid)["associations"]
                values = [tuple(row["facets"][f] for f in fields) for row in rows]
                self.assertEqual(values, pairs if when == "wasl" or (word == b and when == "waqf") else [])

    def test_susi(self):
        who = "susi-an-abu-amr"
        for ctx in ("wasl", "waqf"):
            found = self.find("2:106:6", who, context=ctx, category="hamza.single")["associations"]
            self.assertEqual([x["ops"] for x in found], [["tahqiq", "no_ibdal"]])
        for word in ("2:113:24", "2:113:25"):
            rows = self.find(word, who, context="wasl")["associations"]
            self.assertEqual([x["ops"] for x in rows], [["ikhfa", "ghunna"]])
            self.assertEqual(self.find(word, who, context="waqf")["total"], 0)

    def test_conditional_and_recommended(self):
        rows = self.find("2:109:27", context="waqf", passage="b13b-biamrihi")["associations"]
        self.assertEqual([x["facets"]["rawm_on_ha_requires"] for x in rows], ["no_sila"]*4)
        rows = self.find("2:117:11", context="waqf", all_ops=["rawm"])["associations"]
        self.assertEqual(len(rows), 18)
        self.assertTrue(all(x["facets"]["recommended"] is True for x in rows))
        for ctx in ("wasl", "waqf"):
            self.assertEqual(self.find("2:123:10", context=ctx, all_ops=["ya"])["total"], 20)
        self.assertFalse(self.find("2:123:11")["total"])

    def test_derived_occurrences(self):
        for word in ("2:109:32", "2:113:6", "2:113:12"):
            for reader in ("khalaf-an-hamza", "khallad-an-hamza", "hisham-an-ibn-amir"):
                for mode in ("mentions", "references", "all"):
                    rows = self.find(word, reader, context="waqf", mode=mode)["associations"]
                    self.assertEqual(len(rows), 4 if mode == "all" else 0)
                    self.assertTrue(all(r["facets"]["tanwin"] is False for r in rows))
                self.assertFalse(self.find("2:123:8", reader, context="waqf", all_ops=["rawm"])["total"])
        for word, pid, n in (("2:112:6", "wahuwa-ha", 13), ("2:112:13", "khawf", 18),
                             ("2:112:14", "alayhim", 16)):
            for mode in ("mentions", "references", "all"):
                rows = self.find(word, context="wasl", passage="b13f-"+pid, mode=mode)["associations"]
                self.assertEqual(len(rows), n if mode == "all" else 0)

    def test_no_added_readers(self):
        for word in ("2:112:8", "2:112:9"):
            for ctx in ("wasl", "waqf"):
                result = self.find(word, context=ctx)
                self.assertEqual([x["id"] for x in result["unattributed_passages"]],
                                 ["b13b-falahu-ajruhu"] if ctx == "wasl" else [])
                self.assertFalse(result["associations"])
        self.assertEqual(self.find("2:123:18")["unattributed_passages"][0]["id"], "b13c-rub-end")
        self.assertNotEqual(self.find("2:124:1")["coverage_status"], "outside_pilot")

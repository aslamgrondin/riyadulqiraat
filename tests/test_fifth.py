"""Fifth rubʿ. Reference readings are independent of the query engine."""
import unittest

from riyadul_qiraat.core import build, query, _lookup, read
from riyadul_qiraat.context import combinations
from riyadul_qiraat.__main__ import exports


class FifthQuarter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = build()
        cls.cache = _lookup(cls.db)
        cls.addClassCleanup(cls.db.close)

    def find(self, word, reader=None, **options):
        return query(self.db, word=word, reader=reader, _cache=self.cache, **options)

    def test_pairs_at_boundary(self):
        reader = "warsh-an-nafi"
        expected = [("fath", 2), ("fath", 6), ("taqlil", 4), ("taqlil", 6)]
        pid = "b11c-dunya-badal"
        for key, ctx, pairs in (("2:86:5", "waqf", []), ("2:86:6", "waqf", expected),
                                ("2:86:5", "wasl", expected), ("2:86:6", "wasl", expected),
                                ("2:85:38", "wasl", []), ("2:86:6", "ibtida", [])):
            rows = self.find(key, reader, passage=pid, context=ctx)["associations"]
            self.assertEqual([(r["facets"]["method"], r["facets"]["harakat"]) for r in rows], pairs)
        self.assertEqual([p["variants"] for p in combinations(self.db, reader, "2:86:5+6")],
                         [[pid + ".v" + str(i)] for i in range(1, 5)])

    def test_derived_prefixes(self):
        for reader in ("rawh-an-yaqub", "ruways-an-yaqub"):
            for mode in ("mentions", "references", "all"):
                for ctx in ("wasl", "waqf"):
                    opts = dict(category="ha.vowel", context=ctx, mode=mode)
                    self.assertEqual(self.find("2:79:5", reader, **opts)["total"], int(mode == "all"))
                    self.assertEqual(self.find("2:79:20", reader, **opts)["total"], 1)
        for word, count in (("2:89:26", 1), ("2:90:25", 0)):
            self.assertEqual(self.find(word, "warsh-an-nafi", mode="mentions", category="imala.kafirin")["total"], count)
            self.assertEqual(self.find(word, "warsh-an-nafi", category="imala.kafirin")["total"], 1)

    def test_independent_provenance(self):
        for reader, pages, ops in (("susi-an-abu-amr", [36], ["idgham"]),
                                   ("ruways-an-yaqub", [37, 37], ["idgham", "izhar"])):
            opts = dict(category="idgham.kabir")
            rows = self.find("2:79:5", reader, context="wasl", **opts)["associations"]
            self.assertEqual([r["page"] for r in rows], pages)
            self.assertEqual([r["ops"][0] for r in rows], ops)
            self.assertFalse(self.find("2:79:5", reader, context="waqf", **opts)["total"])

    def test_all_reference_cases(self):
        fixture = read("tests/reference_011.json")
        self.assertEqual(len(fixture["cases"]), 480)
        self.assertEqual([c["id"] for c in fixture["cases"]], [p["test"] for p in fixture["checks"]])
        for case, probe in zip(fixture["cases"], fixture["checks"]):
            opts = {k: case[k] for k in ("word", "reader", "context")}
            self.assertTrue(all(v == probe[k] for k, v in opts.items()))
            found = self.find(passage=probe["passage"], **opts)["associations"]
            self.assertEqual([r["variant_id"] for r in found], probe["expected"], probe["test"])

    def test_role_disambiguation(self):
        for reader, op in (("khalaf-an-hamza", "ta"), ("ishaq-an-khalaf", "ya"),
                           ("idris-an-khalaf", "ya"), ("shuba-an-asim", "ya"), ("hafs-an-asim", "ta")):
            found = self.find("2:85:49", reader, passage="b11b-yamalun")["associations"]
            self.assertEqual([r["ops"] for r in found], [[op]])

    def test_marker_and_booklet(self):
        end = self.find("2:91:30")
        self.assertEqual([p["id"] for p in end["unattributed_passages"]], ["b11c-rub-end"])
        self.assertFalse(self.find("2:91:30", "warsh-an-nafi")["unattributed_passages"])
        page = exports(self.db, "html")["Carnet-de-relecture.html"].decode()
        self.assertIn("b11a-biaydihim", page)
        self.assertIn("Arrêt après liaison</b> · 2:86:6", page)

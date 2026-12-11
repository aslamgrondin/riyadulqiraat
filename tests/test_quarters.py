"""Regressions for rubʿ 2 to 12. Fixed expectations, not inferred from the engine."""
import json
import unittest

from riyadul_qiraat.core import build, query, read, _lookup
from riyadul_qiraat.context import combinations


class QuarterChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = build()
        cls.cache = _lookup(cls.db)
        cls.addClassCleanup(cls.db.close)

    def lookup(self, **args):
        return query(self.db, _cache=self.cache, **args)

    def test_derived_reference(self):
        opts = dict(word="2:58:9", reader="khallad-an-hamza", context="wasl")
        self.assertFalse(self.lookup(mode="references", **opts)["total"])
        result = self.lookup(**opts)["associations"]
        self.assertEqual([(r["kind"], r["ref"]) for r in result], [("general_rule_application","b8b-shituma")])

    def test_inventory(self):
        matrix = read("tests/inventory.json")
        self.assertEqual(len(matrix["readers"]), 20)
        self.assertEqual(len(matrix["cases"]), 247)
        domain = {"fath", "imala", "taqlil", "no_imala", "no_taqlil", "idgham", "no_idgham", "no_ikhfa", "izhar", "ikhfa", "ghunna"}
        for pid, keys, when, *rules in matrix["cases"]:
            self.assertEqual(self.cache[0][pid]["words"], keys.split())
            for idx, reader in enumerate(matrix["readers"], 1):
                for context in ("wasl", "waqf"):
                    expected = set()
                    for rule in rules:
                        token, *ids = rule.split()
                        # A single notice can give different operations for waṣl and waqf.
                        scope, _, op = token.rpartition(":")
                        self.assertIn(scope, ("", "wasl", "waqf"))
                        self.assertIn(op, domain)
                        if when in (context, "both") and scope in ("", context) and str(idx) in ids:
                            expected.add(op)
                    rows = self.lookup(reader=reader,word=keys.split()[0],passage=pid,context=context)["associations"]
                    actual = {op for row in rows for op in row["ops"] if op in domain}
                    self.assertEqual((actual, bool(rows)), (expected, bool(expected)), (pid, reader, context))

    def test_local_combinations(self):
        paths = combinations(self.db)
        self.assertEqual(len(paths), 210)
        self.assertEqual(len({(p["scope"], p["reader"], tuple(p["variants"])) for p in paths}), 210)
        known = {tuple(r) for r in self.db.execute("SELECT reader, variant_id FROM variant_attributions")}
        for path in paths:
            for vid in path["variants"]:
                self.assertIn((path["reader"], vid), known)

    def test_warsh_paired_choices_200_and_201(self):
        def paths(scope):
            return [r["variants"] for r in combinations(self.db, "warsh-an-nafi", scope)]

        couples = paths("2:200:7+10")
        self.assertEqual(couples, [[f"b18b-badal-dhikra.v{i}", f"b18b-dhikra.v{j}"]
                                   for i, j in enumerate((1, 2, 1, 2, 1), 1)])
        readings = self.lookup(reader="warsh-an-nafi", passage="b18b-badal-dhikra",
                               context="wasl")["associations"]
        self.assertEqual([(r["facets"]["badal_harakat"], r["facets"]["ra"]) for r in readings],
                         [(2, "tafkhim"), (2, "tarqiq"), (6, "tafkhim"), (6, "tarqiq"), (4, "tafkhim")])
        for v, scope in ((200, "2:200:18+22"), (201, "2:201:7+10")):
            self.assertEqual(paths(scope), [
                [f"b18d-dunya-{v}.v{i}", f"b18e-akhira-badal-{v}.v{j}"]
                for i, j in ((4, 1), (3, 2), (4, 3), (3, 3))])

    def test_warsh_badal(self):
        paths = combinations(self.db, "warsh-an-nafi", "2:31:12-13_to_15")
        self.assertEqual(len(paths), 18)
        for i, count in enumerate([9, 6, 3], 1):
            self.assertEqual(sum(p["variants"][:2]==[f"b8a-adam.v{i}", f"b8a-anbiuni-badal.v{i}"] for p in paths),count)

    def test_reading_pairs(self):
        opts = dict(reader="susi-an-abu-amr",word="2:55:8",context="wasl")
        self.assertCountEqual([tuple(r["ops"]) for r in self.lookup(**opts)["associations"]],
                              [("fath","tafkhim"), ("imala","tarqiq"), ("imala","tafkhim")])
        self.assertEqual(self.lookup(**opts, all_ops=["fath","tarqiq"])["total"], 0)
        self.assertEqual(self.lookup(**dict(opts,context="waqf"))["total"], 1)

    def test_waqf_target(self):
        for word, count in [("2:45:5",0),("2:45:6",1)]:
            self.assertEqual(self.lookup(word=word, reader="warsh-an-nafi", context="waqf", all_ops=["naql"])["total"], count)

    def test_names_and_structural_markers(self):
        for word in ("2:31:3","2:33:2","2:33:16"):
            found = self.lookup(word=word, reader="warsh-an-nafi",mode="mentions")
            self.assertEqual(len(found["general_mentions"]), 1)
            self.assertFalse(found["associations"])
        for word in ("2:43:7","2:59:18"):
            marker = self.lookup(word=word)
            self.assertFalse(marker["associations"])
            self.assertEqual(marker["unattributed_passages"][0]["category"],"structure.rub_end")

    def test_analogies_and_exclusions(self):
        for reader in ("susi-an-abu-amr","duri-an-abu-amr"):
            self.assertFalse(self.lookup(word="2:54:13",reader=reader,all_ops=["ibdal"])["total"])
            self.assertFalse(self.lookup(word="2:54:20",reader=reader,mode="mentions",category="hamza.single")["total"])
        for word, count in [("2:55:5",1),("2:58:9",0)]:
            self.assertEqual(self.lookup(word=word,reader="warsh-an-nafi",all_ops=["ibdal"])["total"],count)
        for reader in ("khalaf-an-hamza","khallad-an-hamza","hisham-an-ibn-amir"):
            for word, count in [("2:49:7",2),("2:49:15",5)]:
                self.assertEqual(self.lookup(word=word,reader=reader,context="waqf")["total"], count)

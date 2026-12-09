"""Independent checks for the fourth rubʿ and the digital appendix."""
import csv
import io
import unittest

from riyadul_qiraat.core import build, query, _lookup, read
from riyadul_qiraat.__main__ import exports
from riyadul_qiraat.context import combinations


class FourthQuarter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = build()
        cls.cache = _lookup(cls.db)
        cls.readers = read("tests/inventory.json")["readers"]
        cls.addClassCleanup(cls.db.close)

    def find(self, word, reader=None, **options):
        return query(self.db, word=word, reader=reader, _cache=self.cache, **options)

    def test_corrected_vowel_and_provenance(self):
        for i, reader in enumerate(self.readers, 1):
            edited = i not in (1, 5, 6, 13, 14, 15, 16)
            for ctx in ("wasl", "waqf"):
                opts = dict(category="ha.vowel", context=ctx)
                result = self.find("2:74:7", reader, **opts)["associations"]
                self.assertEqual(len(result), 1)
                row = result[0]
                self.assertEqual(row["ops"], ["kasra.ha" if edited else "sukun.ha"])
                self.assertEqual(row["kind"] == "editorial_correction", edited)
                self.assertEqual(self.find("2:74:7",reader,mode="mentions",**opts)["total"], int(not edited))
                if edited:
                    meta = row["facets"]["correction"]
                    self.assertEqual((meta["item"], meta["authorial"], meta["reported"]), (2, False, "damma.ha"))

    def test_edition_in_review_files(self):
        page = exports(self.db, "html")["Carnet-de-relecture.html"].decode()
        self.assertIn("Supplément · rectification n° 2", page)
        self.assertIn("Début de lecture",page)
        raw = exports(self.db, "csv")["review.csv"].decode()
        rows = [r for r in csv.DictReader(io.StringIO(raw)) if r["passage_id"] == "b10c-fahiya-ha"]
        self.assertEqual(len(rows),20)
        self.assertEqual(sum(r["proof"]=="https://quranpedia.app/books/b57/s35.html" for r in rows),13)

    def test_al_an_entry(self):
        for entry, counts in [("lam",[2]),("hamzat_wasl",[2,4,6]),("joined",[2,4,6])]:
            ctx = "wasl" if entry == "joined" else "ibtida"
            found = self.find("2:71:18", "warsh-an-nafi", category="madd.badal",context=ctx,facets={"entry":entry})
            self.assertEqual([r["facets"]["harakat"] for r in found["associations"]],counts)
        self.assertFalse(self.find("2:71:18","ibn-wardan-an-abu-jafar",category="madd.badal")["total"])
        for scope, size in (("2:71:17+18_wasl",2),("2:71:18_ibtida",1)):
            for path in combinations(self.db,"warsh-an-nafi",scope):
                self.assertEqual(len(path["variants"]),size)
                self.assertEqual("b10c-qalu-alan.v1" in path["variants"],size==2)

    def test_unquantified_badal(self):
        for key in ("2:61:41","2:61:52"):
            found = self.find(key,"warsh-an-nafi",category="madd.badal")
            self.assertEqual(len(found["general_mentions"]),1)
            self.assertFalse(found["associations"])
            self.assertFalse(self.find(key,"warsh-an-nafi",category="madd.badal",context="wasl")["general_mentions"])
            self.assertFalse(self.find(key,"qalun-an-nafi",category="madd.badal")["general_mentions"])

    def test_waqf_huzuwan(self):
        for reader in ("khalaf-an-hamza","khallad-an-hamza"):
            opts=self.find("2:67:13",reader,context="waqf")["associations"]
            self.assertCountEqual([tuple(r["ops"]) for r in opts],[("naql","hadhf"),("sukun.zay","ibdal")])
        for reader in ("ishaq-an-khalaf","idris-an-khalaf"):
            self.assertEqual(self.find("2:67:13",reader,context="waqf")["associations"][0]["ops"],["sukun.zay","tahqiq"])

    def test_exclusion_and_end_marker(self):
        self.assertTrue(self.find("2:63:3","susi-an-abu-amr",all_ops=["no_idgham"])["total"])
        self.assertFalse(self.find("2:63:3",all_ops=["idgham"])["total"])
        end = self.find("2:74:37")
        self.assertEqual(end["total"],20)
        self.assertEqual([p["category"] for p in end["unattributed_passages"]],["structure.rub_end"])

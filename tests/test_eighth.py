"""Eighth rubʿ and independent reader exports."""
import csv
import io
import json
import unittest

from scripts.export_readers import first_juz

from riyadul_qiraat.core import build, query, _lookup, read
from riyadul_qiraat.context import combinations


class EighthQuarter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = build()
        cls.cache = _lookup(cls.db)
        cls.addClassCleanup(cls.db.close)

    def find(self, word, reader=None, **options):
        return query(self.db, word=word, reader=reader, _cache=self.cache, **options)

    def test_reference_cases(self):
        fixture = read("tests/reference_014.json")
        self.assertEqual(len(fixture["cases"]), 420)
        self.assertEqual([c["id"] for c in fixture["cases"]], [p["test"] for p in fixture["checks"]])
        for case, probe in zip(fixture["cases"], fixture["checks"]):
            opts = {k: case[k] for k in ("word", "reader", "context")}
            self.assertTrue(all(v == probe[k] for k, v in opts.items()))
            found = self.find(passage=probe["passage"], **opts)["associations"]
            self.assertEqual([r["variant_id"] for r in found], probe["expected"], probe["test"])

    def test_all_ibrahim(self):
        keys = "124:3 125:10 125:14 126:3 127:3 130:5 132:3 133:20 135:10 136:10 140:4".split()
        for key in keys:
            pid = "b14a-ibrahim-"+key.replace(":", "-")
            for ctx in ("wasl", "waqf"):
                rows = self.find("2:"+key, passage=pid, context=ctx)["associations"]
                self.assertEqual(len(rows), 21)
                self.assertEqual(len({r["reader"] for r in rows}), 20)
                self.assertCountEqual([r["reader"] for r in rows if r["ops"] == ["fatha.ha", "alif"]],
                                      ["hisham-an-ibn-amir", "ibn-dhakwan-an-ibn-amir"])
                self.assertEqual(sum(r["ops"] == ["kasra.ha", "ya"] for r in rows), 19)

    def test_warsh_conditions(self):
        reader = "warsh-an-nafi"
        rows = self.find("2:125:11", reader, context="waqf", passage="b14a-musalla")["associations"]
        self.assertEqual([x["ops"] for x in rows], [["taghliz", "fath"], ["tarqiq", "taqlil"]])
        self.assertTrue(rows[0]["facets"]["preferred_by_author"])
        for n in (2, 16, 17, 18, 20, 21):
            for ctx in ("wasl", "waqf"):
                opts = dict(context=ctx, passage="b14b-badal-dhat-ya")
                found = self.find("2:136:"+str(n), reader, **opts)["associations"]
                if n != 21 and ctx == "waqf":
                    self.assertFalse(found)
                    continue
                values = [r["facets"] for r in found]
                self.assertEqual([(x["harakat"], x["method"]) for x in values],
                                 [(2,"fath"),(4,"taqlil"),(6,"fath"),(6,"taqlil")])
                self.assertEqual([x["allowed_arid"] for x in values],
                                 [["qasr","tawassut","ishba"],["tawassut","ishba"],["ishba"],["ishba"]])
                self.assertTrue(all(f["arid_basis"]["derived"] for f in values))

    def test_hamza_after_qul(self):
        for who, count in (("khalaf-an-hamza", 5), ("khallad-an-hamza", 3)):
            opts = dict(context="waqf", reader=who)
            for entry, n in (("joined", count), ("isolated", 2)):
                rows = self.find("2:140:14", facets={"entry":entry}, **opts)["associations"]
                self.assertEqual(len(rows), n)
                self.assertFalse(any("naql" in x["ops"] and "tahqiq.2" in x["ops"] for x in rows))
            self.assertFalse(self.find("2:140:13", **opts)["total"])
            self.assertEqual(len(combinations(self.db, who, "2:140:13+14_waqf")), count)
        warsh = self.find("2:140:14", "warsh-an-nafi", context="wasl")["associations"]
        self.assertCountEqual([r["ops"] for r in warsh], [["naql","hadhf"],["tashil.2"],["ibdal.2","ishba"]])
        self.assertEqual(self.find("2:140:14", "warsh-an-nafi", context="wasl", mode="mentions")["total"], 0)

    def test_explicit_exclusions(self):
        for word in ("2:132:3","2:132:4","2:139:2"):
            for ctx in ("wasl","waqf"):
                opts = dict(reader="susi-an-abu-amr", context=ctx)
                self.assertFalse(self.find(word, all_ops=["idgham"], **opts)["total"])
                self.assertEqual(self.find(word, all_ops=["no_idgham"], **opts)["total"],
                                 int(word=="2:139:2" or ctx=="wasl"))
        self.assertFalse(self.find("2:128:11", all_ops=["idgham"])["total"])
        self.assertEqual(self.find("2:141:15")["unattributed_passages"][0]["id"], "b14c-rub-end")
        self.assertNotEqual(self.find("2:142:1")["coverage_status"], "outside_pilot")

    def test_individual_exports(self):
        files = first_juz(self.db)
        self.assertEqual(len(files), 63)
        meta = json.loads(files["manifest.json"])
        self.assertFalse(meta["scientifically_validated"])
        self.assertEqual(len(meta["readers"]), 20)
        pairs = set()
        for item in meta["readers"]:
            base, role = item["file_stem"], item["id"]
            js = [json.loads(row) for row in files["JSONL/"+base+".jsonl"].splitlines()]
            csv_rows = list(csv.DictReader(io.StringIO(files["CSV/"+base+".csv"].decode("utf-8-sig"))))
            self.assertEqual([(r["variant_id"],r["reader"]) for r in js], [(r["modalité"],role) for r in csv_rows])
            self.assertEqual(len(csv_rows), item["variants"])
            pairs.update((r["variant_id"],r["reader"]) for r in js)
        expected = set(self.db.execute("""SELECT DISTINCT a.variant_id,a.reader FROM associations a
             JOIN anchor_members m ON a.passage_id=m.anchor_id
             WHERE NOT EXISTS (SELECT 1 FROM anchor_members b JOIN quran_words w ON b.location=w.location
             WHERE b.anchor_id=a.passage_id AND (w.surah>2 OR (w.surah=2 AND w.ayah>141)))""").fetchall())
        self.assertEqual(pairs, {tuple(x) for x in expected})
        self.assertEqual(len(pairs), meta["associations"])
        self.assertEqual(len(pairs), 5040)

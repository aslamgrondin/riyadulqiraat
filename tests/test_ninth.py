"""First rubʿ of juzʾ 2. Compare independent expectations for all 20 transmissions."""
import csv
import io
import json
import unittest

from riyadul_qiraat.core import build, query, _lookup, read
from scripts.export_readers import selection


class NinthQuarter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = build()
        cls.cache = _lookup(cls.db)
        cls.addClassCleanup(cls.db.close)

    def find(self, word, reader=None, **options):
        return query(self.db, word=word, reader=reader, _cache=self.cache, **options)

    def test_reference_cases(self):
        fixture = read("tests/reference_015.json")
        self.assertEqual(len(fixture["cases"]), 379)
        self.assertEqual([c["id"] for c in fixture["cases"]], [p["test"] for p in fixture["checks"]])
        for case, probe in zip(fixture["cases"], fixture["checks"]):
            opts = {k: case[k] for k in ("word", "reader", "context")}
            self.assertTrue(all(v == probe[k] for k, v in opts.items()))
            found = self.find(passage=probe["passage"], **opts)["associations"]
            self.assertEqual([r["variant_id"] for r in found], probe["expected"], probe["test"])

    def test_repeated_words_and_boundaries(self):
        for reader in read("tests/inventory.json")["readers"]:
            for ctx in ("wasl", "waqf"):
                word, earlier = "2:142:8", "2:93:17"
                name = "b15a-qiblatihim-" + ctx
                item = self.cache[0][name]
                old = self.cache[0][item["ref"]]
                self.assertEqual(old["words"], [earlier])
                def actions(key, passage):
                    return [r["ops"] for r in self.find(key, reader, passage=passage, context=ctx)["associations"]]
                self.assertEqual(actions(word, name), actions(earlier, old["id"]))
        self.assertEqual(self.find("2:145:20", passage="b15a-walain")["total"], 0)
        self.assertEqual(self.find("2:157:9")["unattributed_passages"][0]["id"], "b15c-rub-end")
        self.assertNotEqual(self.find("2:158:1")["coverage_status"], "outside_pilot")
        self.assertEqual(self.find("2:147:1")["coverage_status"], "not_processed")

    def test_choices_at_both_hamzas(self):
        for reader, initial in (("khalaf-an-hamza", 3), ("khallad-an-hamza", 2)):
            opts = dict(context="waqf", reader=reader)
            self.assertEqual(self.find("2:154:10", passage="b15c-bal-hamza", **opts)["total"], initial)
            self.assertEqual(self.find("2:154:10", passage="b15c-ahya-waqf", **opts)["total"], 5)
            self.assertEqual(self.find("2:157:1", passage="b15c-ulaika-waqf", **opts)["total"], 2)
            self.assertEqual(self.find("2:157:7", passage="b15c-waulaika-waqf", **opts)["total"], 4)
        for word in ("2:157:1", "2:157:7"):
            self.assertFalse(self.find(word, "khalaf-al-ashir", context="waqf", all_ops=["tashil.2"])["total"])

    def test_warsh_lengths_and_prefixed_shay(self):
        choices = self.find("2:143:44", "warsh-an-nafi", passage="b15a-larauf-badal")["associations"]
        self.assertEqual([(r["facets"]["harakat"], r["facets"]["allowed_arid"]) for r in choices],
                         [(2, ["qasr","tawassut","ishba"]), (4, ["tawassut","ishba"]), (6, ["ishba"])])
        for key in ("2:148:18", "2:155:2"):
            for reader, w, s in (("warsh-an-nafi",2,4), ("khalaf-an-hamza",1,4), ("khallad-an-hamza",2,4),
                                 ("hisham-an-ibn-amir",0,4), ("ishaq-an-khalaf",0,0)):
                for ctx, count in (("wasl", w), ("waqf", s)):
                    rows = self.find(key, reader, context=ctx)["associations"]
                    self.assertEqual(len(rows), count)
                    self.assertTrue(all(r["facets"]["derived"] for r in rows))
                    self.assertTrue(all((r["facets"].get("prefix") == "ب") == (key == "2:155:2") for r in rows))

    def test_export_of_ninth_quarter(self):
        files = selection(self.db, (2,142), (2,157))
        self.assertEqual(len(files), 63)
        manifest = json.loads(files["manifest.json"])
        self.assertEqual(manifest["range"], ["2:142","2:157"])
        self.assertFalse(manifest["scientifically_validated"])
        self.assertEqual(len(manifest["readers"]), 20)
        pairs = set()
        for item in manifest["readers"]:
            stem, role = item["file_stem"], item["id"]
            self.assertIn("2:142 à 2:157", files["Carnets/"+stem+".html"].decode())
            records = [json.loads(row) for row in files["JSONL/"+stem+".jsonl"].splitlines()]
            table = list(csv.DictReader(io.StringIO(files["CSV/"+stem+".csv"].decode("utf-8-sig"))))
            self.assertEqual([(x["variant_id"],x["reader"]) for x in records], [(r["modalité"],role) for r in table])
            for row in records:
                self.assertTrue(row["words"] and all(w.startswith("2:") and 142 <= int(w.split(":")[1]) <= 157
                                                     for w in row["words"]))
                pairs.add((row["variant_id"],role))
        expected = set(self.db.execute("SELECT variant_id,reader FROM associations WHERE passage_id LIKE 'b15%'"))
        self.assertEqual(pairs, {tuple(x) for x in expected})
        self.assertEqual(len(pairs), manifest["associations"])
        self.assertEqual(len(pairs), 603)

    def test_unavailable_ranges(self):
        for start,end in (((2,157),(2,142)), ((2,157),(2,203)), ((2,147),(2,147)), ((2,0),(2,10))):
            with self.assertRaises(ValueError):
                selection(self.db, start, end)

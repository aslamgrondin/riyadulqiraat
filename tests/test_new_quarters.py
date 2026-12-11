"""Reader selections must be reproducible and retain every linked modality."""
import csv
import io
import json
import unittest

from riyadul_qiraat.carnet import render
from riyadul_qiraat.core import build, query, read
from scripts.export_readers import selection


class QuarterExports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = build()
        cls.addClassCleanup(cls.db.close)

    def verify_interval(self, number, start, end, links):
        files = selection(self.db, (2, start), (2, end))
        manifest = json.loads(files["manifest.json"])
        self.assertEqual(len(files), 63)
        self.assertEqual(len(manifest["readers"]), 20)
        self.assertEqual(manifest["associations"], links)
        self.assertFalse(manifest["scientifically_validated"])
        self.assertEqual(manifest["range"], [f"2:{start}", f"2:{end}"])
        found = []
        for item in manifest["readers"]:
            role, stem = item["id"], item["file_stem"]
            data = [json.loads(row) for row in files["JSONL/"+stem+".jsonl"].splitlines()]
            table = csv.DictReader(io.StringIO(files["CSV/"+stem+".csv"].decode("utf-8-sig")))
            self.assertEqual([x["variant_id"] for x in data], [x["modalité"] for x in table])
            self.assertEqual(len(data), item["variants"])
            self.assertEqual(len({t["passage_id"] for t in data}), item["passages"])
            self.assertIn(f"2:{start} à 2:{end}", files["Carnets/"+stem+".html"].decode())
            for row in data:
                self.assertEqual(row["reader"], role)
                self.assertTrue(row["words"] and all(w.startswith("2:") and start <= int(w.split(":")[1]) <= end
                                                    for w in row["words"]))
                found.append((row["variant_id"], role))
        expected = [tuple(row) for row in self.db.execute(
            "SELECT variant_id,reader FROM associations WHERE passage_id LIKE ?", (f"b{number}%",))]
        self.assertEqual(len(set(found)), links)
        self.assertCountEqual(expected, found)
        fixture = read(f"tests/reference_0{number}.json")
        self.assertEqual([c["id"] for c in fixture["cases"]], [c["test"] for c in fixture["checks"]])
        self.assertEqual({r["id"] for r in manifest["readers"]}, {c["reader"] for c in fixture["cases"] if c["reader"]})

    def test_tenth_quarter(self):
        self.verify_interval(16, 158, 176, 610)
        result = query(self.db, word="2:176:14")
        self.assertEqual([r["id"] for r in result["unattributed_passages"]], ["b16c-rub-end"])

    def test_eleventh_quarter(self):
        self.verify_interval(17, 177, 188, 678)
        result = query(self.db, word="2:188:17")
        self.assertEqual([r["id"] for r in result["unattributed_passages"]], ["b17c-rub-end"])
        self.assertNotEqual(query(self.db, word="2:189:1")["coverage_status"], "outside_pilot")

    def test_twelfth_quarter(self):
        self.verify_interval(18, 189, 202, 463)
        result = query(self.db, word="2:202:8")
        self.assertEqual([r["id"] for r in result["unattributed_passages"]], ["b18b-rub-end"])
        self.assertEqual(query(self.db, word="2:203:1")["coverage_status"], "outside_pilot")

    def test_warsh_numeric_badal_in_booklet(self):
        page = render(self.db, reader_id="warsh-an-nafi", start=(2, 189), through=(2, 202))
        for i, lengths in ((1, "2 / 4 / 6 temps"), (2, "2 / 6 temps")):
            entry = page.split(f'id="b18b-dhikra.v{i}"', 1)[1].split('<div class="entry"', 1)[0]
            self.assertIn("Badal compatible</b> &nbsp; " + lengths, entry)

    def test_tatawwaa_is_occurrence_specific(self):
        for role in ("ruways-an-yaqub", "rawh-an-yaqub"):
            for pid, word, initial in (("b16a-tatawwaa", "2:158:19", "ya"),
                                       ("b17b-tatawwaa", "2:184:21", "ta")):
                rows = query(self.db, passage=pid, reader=role, word=word, context="wasl")["associations"]
                self.assertEqual([row["ops"][0] for row in rows], [initial])

    def test_qul_contact_and_stop_constraints(self):
        contact = "b17d-sami-alim"
        for word, count in (("2:181:12", 0), ("2:181:13", 1), ("2:181:14", 1)):
            rows = query(self.db, word=word, passage=contact, context="wasl")["associations"]
            self.assertEqual([r["ops"] for r in rows], [["no_idgham"]] * count)
        for word, count in (("2:185:38", 0), ("2:185:39", 20)):
            result = query(self.db, word=word, context="waqf", passage="b17c-allah")
            self.assertEqual(result["total"], count)

    def test_open_measure_and_distinct_hamzas(self):
        for role, expected in (("hisham-an-ibn-amir", "tahqiq"), ("khalaf-an-hamza", "ibdal"),
                               ("khallad-an-hamza", "ibdal")):
            opts = dict(word="2:177:42", reader=role, context="waqf")
            inner = query(self.db, passage="b17a-basa-mediane", **opts)["associations"]
            self.assertEqual([r["ops"][0] for r in inner], [expected])
            final = query(self.db, passage="b17a-basa-finale", **opts)["associations"]
            self.assertEqual(len(final), 5)
            pending = [r for r in final if r["facets"].get("measure_pending")]
            self.assertEqual(len(pending), 1)
            self.assertNotIn("alifs", pending[0]["facets"])
            self.assertTrue(pending[0]["issue"])

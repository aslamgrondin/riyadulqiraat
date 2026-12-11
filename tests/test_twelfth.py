"""Fourth rubʿ of juzʾ 2. Occurrences, contacts and inherited rulings."""
import unittest

from riyadul_qiraat.core import _lookup, build, query


class TwelfthQuarter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = build()
        cls.addClassCleanup(cls.db.close)
        cls.cache = _lookup(cls.db)
        cls.records, _, cls.roles = cls.cache

    def rows(self, passage, word=None, context=None, **options):
        return query(self.db, passage=passage, word=word, context=context,
                     _cache=self.cache, **options)["associations"]

    def test_three_verbs_and_imperative(self):
        omit = self.roles["hamza"] + self.roles["kisai"] + self.roles["khalaf-al-ashir"]
        for n, verb in ((13, "tuqatiluhum"), (18, "yuqatilukum"), (21, "qatalukum"), (22, "faqtuluhum")):
            pid, word = "b18a-" + verb, f"2:191:{n}"
            self.assertEqual(self.records[pid]["words"], [word])
            for ctx in ("wasl", "waqf"):
                rows = self.rows(pid, word, ctx)
                self.assertCountEqual([r["reader"] for r in rows], self.roles["all"])
                for row in rows:
                    drop = n == 22 or row["reader"] in omit
                    self.assertEqual([op for op in row["ops"] if op.endswith(".alif")],
                                     ["hadhf.alif" if drop else "ithbat.alif"])
                    self.assertEqual(row["facets"].get("series"), None if n == 22 else "2:191:13+18+21")

    def test_rafath_fusuq_jidal(self):
        first_two = self.roles["ibn-kathir"] + self.roles["abu-amr"] + self.roles["yaqub"]
        for n, noun in ((9, "rafath"), (11, "fusuq"), (13, "jidal")):
            pid, word = "b18b-" + noun, f"2:197:{n}"
            raised = self.roles["abu-jafar"] + (first_two if n != 13 else [])
            rows = self.rows(pid, word, "wasl")
            self.assertCountEqual([(r["reader"], r["ops"]) for r in rows],
                                  [(who, ["raf", "tanwin"] if who in raised else ["fath", "no_tanwin"])
                                   for who in self.roles["all"]])
            self.assertFalse(self.rows(pid, word, "waqf"))

    def test_seven_faces_at_each_contact(self):
        faces = [(s, length, True) for s in ("sukun", "ishmam") for length in ("qasr", "tawassut", "madd")]
        faces.append(("rawm", "qasr", False))
        for pid, left, right, letters, before in (
                ("b18d-haythu-thaqiftumuhum", "2:191:2", "2:191:3", "ثث", "lin"),
                ("b18d-yaqulu-200", "2:200:14", "2:200:15", "لر", "madd"),
                ("b18d-yaqulu-201", "2:201:3", "2:201:4", "لر", "madd")):
            self.assertEqual(self.records[pid]["words"], [left, right])
            for word in (left, right):
                rows = self.rows(pid, word, "wasl")
                self.assertEqual([(r["reader"], r["ops"]) for r in rows], [("susi-an-abu-amr", ["idgham"])] * 7)
                facets = [r["facets"] for r in rows]
                self.assertTrue(all(f["letters"] == list(letters) and f["preceded_by"] == before for f in facets))
                self.assertCountEqual([(f["signal"], f["length"], f["full_assimilation"]) for f in facets], faces)
                self.assertFalse(self.rows(pid, word, "waqf"))

    def test_internal_contact_and_exclusions(self):
        self.assertEqual(self.records["b18d-manasikakum"]["words"], ["2:200:3"])
        for ctx in ("wasl", "waqf"):
            row, = self.rows("b18d-manasikakum", "2:200:3", ctx)
            self.assertEqual((row["reader"], row["ops"], row["facets"]["letters"]),
                             ("susi-an-abu-amr", ["idgham"], ["ك", "ك"]))
        for pid, left, right, excluded, reason in (
                ("b18d-haram-bishahr", "2:194:2", "2:194:3", "ikhfa", "preceding_sakin"),
                ("b18d-ashad-dhikra", "2:200:9", "2:200:10", "idgham", "shadda")):
            self.assertEqual(self.records[pid]["words"], [left, right])
            for word in (left, right):
                row, = self.rows(pid, word, "wasl")
                self.assertEqual((row["reader"], row["ops"]), ("susi-an-abu-amr", ["no_" + excluded]))
                self.assertEqual(row["facets"]["reason"], reason)
                self.assertFalse(self.rows(pid, word, "waqf"))

    def test_mim_and_sakt_stop_targets(self):
        contacts = [("2:195:7", "2:195:8"), ("2:200:6", "2:200:7"), ("2:200:7", "2:200:8")]
        for i, (left, right) in enumerate(contacts, 1):
            for name in ("mim", "sukun", "sakt"):
                pid = f"b18c-{name}-{i}"
                self.assertEqual(self.records[pid]["words"], [left, right])
                self.assertFalse(self.rows(pid, left, "waqf"))
                if name != "sakt":
                    self.assertFalse(self.rows(pid, right, "waqf"))
            pid = f"b18c-sakt-{i}"
            self.assertEqual(self.records[pid]["ref"], "b4-sakt-2")
            for word, ctx in ((left, "wasl"), (right, "wasl"), (right, "waqf")):
                rows = self.rows(pid, word, ctx)
                self.assertCountEqual([(r["reader"], r["ops"]) for r in rows], [
                    ("khalaf-an-hamza", ["sakt"]), ("khalaf-an-hamza", ["no_sakt"]),
                    ("khallad-an-hamza", ["no_sakt"])])
                self.assertTrue(all(r["facets"]["naql"] is False for r in rows))
                if ctx == "waqf":
                    self.assertTrue(all(r["facets"]["waqf_target"] == right for r in rows))

    def test_genitive_nas_and_quarter_end(self):
        for word in ("2:189:7", "2:200:12", "2:199:6"):
            for ctx in ("wasl", "waqf"):
                rows = self.rows(None, word, ctx, category="imala.nas")
                self.assertEqual([(r["reader"], r["ops"]) for r in rows],
                                 [] if word == "2:199:6" else [("duri-an-abu-amr", ["imala"])])
        end = query(self.db, word="2:202:8", _cache=self.cache)
        self.assertEqual([p["id"] for p in end["unattributed_passages"]], ["b18b-rub-end"])
        self.assertFalse(self.rows("b18b-rub-end"))

    def test_applications_are_not_mentions(self):
        for pid, record in self.records.items():
            if not pid.startswith(("b18c-", "b18e-")):
                continue
            self.assertEqual(record["ref_kind"], "application")
            self.assertTrue(self.rows(pid, source="general_rule_application"), pid)
            self.assertFalse(self.rows(pid, mode="mentions"), pid)
            for variant in record["variants"]:
                self.assertEqual(variant["facets"]["inherited_from"], record["ref"])
        self.assertTrue(self.rows("b18d-dunya-200", "2:200:18", mode="mentions"))
        self.assertTrue(self.rows("b18d-dunya-201", "2:201:7", source="general_rule_application"))
        self.assertFalse(self.rows("b18d-dunya-201", "2:201:7", mode="mentions"))

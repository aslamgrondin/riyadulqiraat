"""Structural regression checks for the ten readings in Al-Budūr."""

import json
import unittest
from collections import Counter
from pathlib import Path


REGISTRY = Path(__file__).resolve().parents[1] / "registry"


def read_file(filename):
    return json.loads((REGISTRY / filename).read_text(encoding="utf-8"))


class ReaderRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = read_file("readers.json")
        cls.symbols = read_file("reader_symbols.json")
        cls.roles = {r["id"]: r for r in cls.data["readings"] + cls.data["narrations"]}

    def test_role_cardinalities(self):
        people = {p["id"] for p in self.data["persons"]}
        self.assertEqual(len(people), 28)
        self.assertEqual(len(self.data["persons"]), len(people))
        self.assertEqual(len(self.roles), 30)
        imams = {r["id"] for r in self.data["readings"]}
        self.assertEqual(len(imams), 10)
        self.assertEqual(len(self.data["readings"]), 10)
        narrations = self.data["narrations"]
        self.assertEqual(len(narrations), 20)
        self.assertEqual(Counter(n["reading_id"] for n in narrations), dict.fromkeys(imams, 2))
        self.assertEqual({r["person_id"] for r in self.roles.values()}, people)
        for role in self.roles.values():
            self.assertTrue(role["source_pages"])
            self.assertTrue(set(role["source_pages"]) <= set(self.data["source"]["pages"]))

    def test_shared_identities_are_not_shared_roles(self):
        for person, expected in {
            "person-khalaf": {"khalaf-an-hamza", "khalaf-al-ashir"},
            "person-duri": {"duri-an-abu-amr", "duri-an-kisai"},
        }.items():
            actual = {k for k, v in self.roles.items() if v["person_id"] == person}
            self.assertEqual(actual, expected)
        self.assertEqual(self.roles["khalaf-an-hamza"]["reading_id"], "hamza")
        self.assertNotIn("reading_id", self.roles["khalaf-al-ashir"])
        self.assertEqual(self.roles["duri-an-abu-amr"]["reading_id"], "abu-amr")
        self.assertEqual(self.roles["duri-an-kisai"]["reading_id"], "kisai")

    def test_paths_stay_within_their_narration(self):
        paths = self.data["transmission_paths"]
        self.assertEqual(len(paths), 21)
        self.assertEqual(len({p["id"] for p in paths}), 21)
        by_role = Counter(p["narration_id"] for p in paths)
        expected = {n["id"]: 1 for n in self.data["narrations"]}
        expected["idris-an-khalaf"] = 2
        self.assertEqual(by_role, expected)
        names = {p["narration_id"]: p["name_ar"] for p in paths}
        self.assertEqual(names["duri-an-abu-amr"], "أبو الزعراء")
        self.assertEqual(names["duri-an-kisai"], "جعفر بن محمد النصيبي")
        self.assertEqual(names["warsh-an-nafi"], "الأزرق")

    def test_symbol_requires_a_scheme(self):
        self.assertEqual(self.symbols["usage"], "display_only")
        rows = self.symbols["symbols"]
        lookup = {(s["scheme"], s["symbol"]): s["role_id"] for s in rows}
        self.assertEqual(len(rows), len(lookup))
        self.assertEqual(len(lookup), 30)
        self.assertEqual(set(lookup.values()), set(self.roles))
        self.assertEqual(lookup["shatibiyya", "ض"], "khalaf-an-hamza")
        self.assertEqual(lookup["durra", "ض"], "ishaq-an-khalaf")
        self.assertEqual(lookup["durra", "ط"], "ruways-an-yaqub")
        self.assertEqual(lookup["durra", "ي"], "rawh-an-yaqub")
        self.assertEqual(lookup["shatibiyya", "ط"], "duri-an-abu-amr")
        self.assertEqual(lookup["shatibiyya", "ت"], "duri-an-kisai")

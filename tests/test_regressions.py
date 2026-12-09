"""Régressions du premier rubʿ, al-Qāḍī p. 19–21 et 24, et séparation des exports."""

import sys
import unittest
from unittest.mock import patch

from riyadul_qiraat import __main__ as cli
from riyadul_qiraat.core import build, query


# Les deux parcours ont les mêmes six couples (badal, ʿāriḍ).
PAIRS = (
    ("qasr", "qasr"),
    ("qasr", "tawassut"),
    ("qasr", "ishba"),
    ("tawassut", "tawassut"),
    ("tawassut", "ishba"),
    ("ishba", "ishba"),
)


class Regressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = build()
        cls.addClassCleanup(cls.db.close)

    def check_pairs(self, words, end, badal_id, arid_id):
        # Une erreur identique dans les deux sens ne doit pas valider le couple.
        paired = len(words) == 2
        for word in words:
            rows = query(self.db, reader="warsh-an-nafi", word=word,
                         passage=badal_id, context="wasl")["associations"]
            self.assertEqual(len(rows), 3)
            forward = []
            for row in rows:
                self.assertEqual(row["words"], words)
                facets = row["facets"]
                degree = row["ops"][-1]
                if paired:
                    self.assertTrue(facets["paired"])
                    self.assertEqual(facets["length"], degree)
                    self.assertEqual(facets["waqf_target"], end)
                    self.assertIn("equal_badal", row["ops"])
                forward.extend((degree, stop) for stop in facets["allowed_arid"])
            self.assertCountEqual(forward, PAIRS)

        result = query(self.db, reader="warsh-an-nafi", word=end,
                       passage=arid_id, context="waqf")
        self.assertIn(arid_id, result["related_constraints"])
        if paired:
            self.assertIn(badal_id, result["related_constraints"])
        self.assertEqual(result["total"], 3)
        reverse = []
        for row in result["associations"]:
            facets = row["facets"]
            self.assertEqual(facets["badal_targets"], words)
            self.assertEqual(facets["waqf_target"], end)
            self.assertIs(facets["requires_equal_badal"], paired)
            reverse.extend((degree, row["ops"][-1]) for degree in facets["allowed_badal"])
        self.assertCountEqual(reverse, PAIRS)
        self.assertCountEqual(reverse, forward)

    def test_warsh_badal_2_4(self):
        self.check_pairs(["2:4:10"], "2:4:12", "b3-badal", "b6d-arid-yuqinun")

    def test_warsh_equal_badal_2_8(self):
        self.check_pairs(["2:8:5", "2:8:8"], "2:8:11", "b4-badal-pair", "b6d-arid-muminin")

    def check_evidence(self, word, passage, origin, kind, modes):
        for mode in ("mentions", "references", "all"):
            with self.subTest(word=word, mode=mode):
                rows = query(self.db, word=word, reader="hamza", passage=passage,
                             context="waqf", mode=mode)["associations"]
                expected = [(reader, ("tashil", length))
                            for reader in ("khalaf-an-hamza", "khallad-an-hamza")
                            for length in ("madd", "qasr")] if mode in modes else []
                self.assertCountEqual([(r["reader"], tuple(r["ops"])) for r in rows], expected)
                for row in rows:
                    self.assertEqual(row["kind"], kind)
                    self.assertEqual(row["ref"], origin)

    def test_explicit_despite_comparison_2_22(self):
        self.check_evidence("2:22:7", "b6c-bina-waqf", "b6b-adaat",
                            "explicit_named", {"mentions", "references", "all"})

    def test_inherited_only_2_23(self):
        self.check_evidence("2:23:14", "b6c-shuhada", "b6c-bina-waqf",
                            "resolved_cross_reference", {"references", "all"})
        for reader in ("hisham-an-ibn-amir", "warsh-an-nafi"):
            self.assertEqual(query(self.db, word="2:23:14", reader=reader,
                                   passage="b6c-shuhada", mode="all")["total"], 0)

    def check_private_guard(self, statement, error):
        # La base est en mémoire. Un seul marqueur synthétique suffit à bloquer le ZIP.
        self.addCleanup(self.db.rollback)
        self.assertEqual(self.db.execute(statement, ("private-test-marker",)).rowcount, 1)
        with patch.object(cli, "read") as read_manifest:
            with self.assertRaisesRegex(ValueError, error):
                cli.public_package(self.db, {})
            read_manifest.assert_not_called()

    def test_public_package_rejects_private_word(self):
        self.check_private_guard(
            "UPDATE quran_words SET original=? WHERE location='2:4:10'",
            "Texte privé interdit",
        )

    def test_public_package_rejects_private_passage(self):
        self.check_private_guard(
            "UPDATE book_passages SET local_text=? WHERE id='b3-badal'",
            "Texte source privé interdit",
        )

    def test_local_full_package_blocked_before_import(self):
        with patch.object(sys, "argv", ["riyadul_qiraat", "package", "--profile", "local-full"]), \
                patch.object(cli, "build") as build_db, patch.object(cli, "atomic") as write_file:
            with self.assertRaisesRegex(ValueError, "Aucun ZIP de données privées"):
                cli.main()
            build_db.assert_not_called()
            write_file.assert_not_called()


if __name__ == "__main__":
    unittest.main()

"""Local path regressions for the second juzʾ."""
import unittest

from riyadul_qiraat.context import combinations
from riyadul_qiraat.core import build, query


class SecondJuzPaths(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = build()
        cls.addClassCleanup(cls.db.close)

    def paths(self, reader, scope):
        return [p["variants"] for p in combinations(self.db, reader, scope)]

    def test_warsh_badal_lin(self):
        reader, pid = "warsh-an-nafi", "b16b-abaahum-shayan"
        self.assertEqual(self.paths(reader, "2:170:17+20"), [[f"{pid}.v{i}"] for i in range(1, 5)])
        for word, context, count in (("2:170:17", "wasl", 4), ("2:170:17", "waqf", 0), ("2:170:20", "waqf", 4)):
            rows = query(self.db, reader=reader, passage=pid, word=word, context=context)["associations"]
            self.assertEqual([(r["facets"]["badal_harakat"], r["facets"]["lin_harakat"]) for r in rows],
                             [(2, 4), (4, 4), (6, 4), (6, 6)][:count])

    def test_warsh_fath_and_taqlil(self):
        reader = "warsh-an-nafi"
        self.assertEqual(self.paths(reader, "2:177:12+15+18+19+24+25+34_wasl"), [
            [f"b17a-badal-dhat.v{i}", f"b17d-qurba.v{q}", f"b17d-yatama.v{y}"]
            for i, (q, y) in enumerate([(4, 3), (3, 2), (4, 3), (3, 2)], 1)])
        self.assertEqual(self.paths(reader, "2:178:3+13+14+20_wasl"), [
            [f"b17b-badal-dhat-lin.v{i}", f"b17d-untha.v{m}", f"b17d-bil-untha.v{m}"]
            for i, m in enumerate([4, 3, 4, 4, 3, 3], 1)])

    def test_qalun_paired_ya(self):
        self.assertEqual(self.paths("qalun-an-nafi", "2:186:9+10+11+16+17_wasl"), [
            [f"b17c-qalun-six.v{i}", f"b17c-dai.v{m}", f"b17c-daan.v{m}"]
            for i, m in enumerate([5, 5, 4, 4, 4, 4], 1)])

    def test_conditional_sakt(self):
        for who, isolated, after_sakt in (("khalaf-an-hamza", [5, 6, 7], [5, 6]),
                                          ("khallad-an-hamza", [6, 7], [])):
            for mode, ids in (("isolated", isolated), ("after_no_sakt", [6, 7]), ("after_sakt", after_sakt)):
                self.assertEqual(self.paths(who, "2:184:13_waqf_" + mode),
                                 [[f"b17e-ayyam-ukhar.v{i}"] for i in ids])

    def test_hamza_stops_and_idgham_schools(self):
        for reader, last, medial in (("hisham-an-ibn-amir", 6, 4), ("khalaf-an-hamza", 5, 2),
                                     ("khallad-an-hamza", 5, 2)):
            self.assertEqual(self.paths(reader, "2:177:42_waqf"), [
                [f"b17a-basa-finale.v{i}", f"b17a-basa-mediane.v{medial}"] for i in (1, 2, 3, 4, last)])
        for school, ids in ((1, [1, 2, 3]), (2, [3])):
            self.assertEqual(self.paths("susi-an-abu-amr", f"2:185:1-2_wasl_school_{school}"),
                             [[f"b17d-shahr-ramadan.v{i}"] for i in ids])

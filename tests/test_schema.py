import copy
import json
from pathlib import Path
import unittest

from riyadul_qiraat.schema_check import _check_subset, validate_record


class PassageSchema(unittest.TestCase):
    def setUp(self):
        self.record = {
            "id": "b6b-test", "section": "s3", "page": 23, "kind": "word",
            "topic": "مثال", "locator": "Cas fictif", "words": ["2:17:7"],
            "category": "hamza.waqf", "variants": [{
                "ar": "مثال", "fr": "Exemple", "context": "waqf",
                "ops": ["test"], "mentions": [["مثال", "test"]], "facets": {},
            }],
        }

    def test_all_canonical_records(self):
        root = Path(__file__).resolve().parents[1] / "data" / "canonical"
        files = sorted(root.glob("budur-*.jsonl"))
        self.assertTrue(files)
        for source in files:
            for line, raw in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
                with self.subTest(file=source.name, line=line):
                    validate_record(json.loads(raw))

    def test_open_properties_and_no_mutation(self):
        self.record.update(note="Annotation", page=23.0)
        before = copy.deepcopy(self.record)
        validate_record(self.record)
        self.assertEqual(self.record, before)
        validate_record(dict(self.record, words=[], variants=[], kind="surah_boundary",
                             boundary=[1, 114], ref="b2-basmala"))

    def test_required_fields(self):
        for path in ((), ("variants", 0)):
            obj = self.record if not path else self.record["variants"][0]
            for field in obj.keys() - {"facets"}:
                with self.subTest(path=path, field=field):
                    test = copy.deepcopy(self.record)
                    del (test if not path else test["variants"][0])[field]
                    with self.assertRaisesRegex(ValueError, field):
                        validate_record(test)

    def test_reject_invalid_records(self):
        for value in (None, [], "not a record", False):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_record(value)
        for key, bad in {
            "id": ["b-test", "b6bb-test", "b1-u\n", 4], "section": ["s", "s٣", 3],
            "page": [0, -1, True, 2.5, "23", None], "topic": ["", False],
            "locator": ["", []], "kind": ["paragraph", None],
            "boundary": [[1], [1, 2, 3], [0, 2], [1, 115], [True, 1]],
            "category": ["not.in.schema", {}], "ref": [False],
            "words": ["2:1:1", ["2:1:1", "2:1:1"], ["2:0:1"], ["2:1:01"],
                      ["2:1:1\n"], ["2:1"], [[]]],
            "variants": [None, [{}], [1]],
        }.items():
            for value in bad:
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    validate_record(dict(self.record, **{key: value}))

    def test_reject_invalid_variant_and_report_path(self):
        for key, bad in {
            "ar": ["", 0], "fr": [False, ""], "context": ["other", True],
            "ops": [[], [False], "x"], "mentions": [
                [], ["raw"], [["x"]], [["x", "y", "z"]], [["x", {}]],
            ], "facets": [None, [], 0],
        }.items():
            for value in bad:
                with self.subTest(key=key, value=value):
                    variant = dict(self.record["variants"][0], **{key: value})
                    with self.assertRaises(ValueError) as err:
                        validate_record(dict(self.record, variants=[variant]))
                    self.assertIn(f"b6b-test $.variants[0].{key}", str(err.exception))

    def test_unsupported_schema_changes_fail_closed(self):
        for rule in ({"type": "boolean"}, {"type": "string", "format": "uri"},
                     {"type": "array", "items": {"oneOf": []}},
                     {"type": "array", "uniqueItems": True, "items": {"type": "integer"}}):
            with self.subTest(rule=rule), self.assertRaises(ValueError):
                _check_subset(rule)

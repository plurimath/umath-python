"""parse_model_json through the extension, and the refusal classes."""
import json
import unittest
from pathlib import Path

import umath


CASES = json.loads((Path(__file__).parent / "model-cases.json").read_text(encoding="utf-8"))


class ModelParseTests(unittest.TestCase):
    def test_pinned_model_cases_match(self):
        for row in CASES:
            if not row.get("ok", True):
                continue
            with self.subTest(input=row["input"]):
                model = umath.parse_model_json(row["input"], decimal=row.get("decimal", "."))
                self.assertEqual(model, row["model"])

    def test_refusal_is_a_parse_error_with_offsets(self):
        with self.assertRaises(umath.ParseError) as raised:
            umath.parse_model_json("x)")
        self.assertIsInstance(raised.exception.byte_offset, int)
        self.assertIsInstance(raised.exception.char_offset, int)

    def test_argument_validation(self):
        with self.assertRaises(TypeError):
            umath.parse_model_json(1)
        with self.assertRaises(ValueError):
            umath.parse_model_json("x\0y")
        with self.assertRaises(ValueError):
            umath.parse_model_json("x", decimal="bad")
        with self.assertRaises(UnicodeEncodeError):
            umath.parse_model_json("\ud800")


if __name__ == "__main__":
    unittest.main()

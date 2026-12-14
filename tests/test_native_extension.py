"""The extension module's transport queries and envelope contract."""
import json
import unittest

import umath as stage
from umath import _umath_native as extension


class NativeExtensionTests(unittest.TestCase):
    def test_transport_queries(self):
        self.assertEqual(extension.abi_version(), 1)
        self.assertNotEqual(extension.engine_version(), "")

    def test_legacy_envelope_shape(self):
        reply = json.loads(extension.parse_legacy_json("x+1", "."))
        self.assertIs(reply["ok"], True)
        self.assertEqual(reply["abi_version"], 1)
        self.assertEqual(reply["text"], "x+1")
        self.assertIn("legacy_tree", reply)
        self.assertIn("umath_tree", reply["bound"])
        self.assertIn("model", reply["bound"])

    def test_engine_preprocesses_the_label_and_entities(self):
        reply = json.loads(extension.parse_legacy_json("a<b # label", "."))
        self.assertIs(reply["ok"], True)
        self.assertEqual(reply["text"], "a&#x3c;b")

    def test_legacy_refusal_envelope(self):
        reply = json.loads(extension.parse_legacy_json("x)", "."))
        self.assertIs(reply["ok"], False)
        self.assertEqual(reply["error"]["category"], "parse_error")
        self.assertIsInstance(reply["error"]["byte_offset"], int)

    def test_unsupported_decimal_is_an_invalid_argument(self):
        reply = json.loads(extension.parse_legacy_json("x", ";"))
        self.assertIs(reply["ok"], False)
        self.assertEqual(reply["error"]["category"], "invalid_argument")

    def test_model_envelope_shape(self):
        reply = json.loads(extension.parse_model_json("x+1", "."))
        self.assertIs(reply["ok"], True)
        self.assertIn("decimal", reply["model"])

    def test_python_surface_uses_the_extension(self):
        self.assertIsNotNone(stage._umath_native)


if __name__ == "__main__":
    unittest.main()

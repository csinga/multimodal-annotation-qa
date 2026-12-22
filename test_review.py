import json
from pathlib import Path
import unittest

import review as model


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads(Path(__file__).with_name('example.json').read_text(encoding="utf-8"))

    def test_matching(self):
        r = model.analyze(self.sample)
        self.assertEqual(len(r["matches"]), 2)
        self.assertEqual(r["extra"], [1])
        self.assertEqual(r["timing"], [[1, "overlap or out of order"]])

    def test_empty(self):
        self.sample["predictions"] = []
        self.assertEqual(model.analyze(self.sample)["missed"], [0,1])

    def test_language(self):
        self.assertEqual(model.words("ÉCOLE !"), ["école"])
        self.assertEqual(model.edit_distance(["a","b"], ["a","c","b"]), 1)

    def test_invalid_box(self):
        with self.assertRaises(ValueError):
            model.area([4,0,4,8])


if __name__ == "__main__":
    unittest.main()

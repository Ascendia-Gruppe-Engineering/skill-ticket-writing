"""Tests for the strategy-language deterministic evaluator.

Run from the repo root with:  python -m unittest discover -s tests -v
"""

import importlib.util
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPT = os.path.join(ROOT, "scripts", "strategy_language_eval.py")
SAMPLES = os.path.join(ROOT, "samples")


def load_module():
    """Fresh import each time so config mutations don't leak between tests."""
    spec = importlib.util.spec_from_file_location("sl_eval", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(name):
    with open(os.path.join(SAMPLES, name), encoding="utf-8") as fh:
        return fh.read()


class SampleFixtures(unittest.TestCase):
    def setUp(self):
        self.m = load_module()

    def test_before_fails(self):
        r = self.m.evaluate(read("sample_before.txt"))
        self.assertFalse(r["passed"], "rule-breaking sample should FAIL")

    def test_after_passes(self):
        r = self.m.evaluate(read("sample_after.txt"))
        self.assertTrue(r["passed"], "clean sample should PASS")


class BannedWords(unittest.TestCase):
    def setUp(self):
        self.m = load_module()

    def test_load_bearing_flagged(self):
        r = self.m.evaluate("This load-bearing assumption drives everything.")
        self.assertIn("load-bearing", r["details"]["hype"])

    def test_claudism_flagged(self):
        r = self.m.evaluate("Let's delve into the tapestry and showcase the results.")
        tics = r["details"]["tics"]
        self.assertTrue(any(t in tics for t in ("delve", "delve into", "showcase")))

    def test_shall_fails_check(self):
        r = self.m.evaluate("Vendors shall provide documentation on request.")
        self.assertFalse(r["checks"]["no 'shall'"])


class Tokeniser(unittest.TestCase):
    def setUp(self):
        self.m = load_module()

    def test_bullet_list_not_one_giant_sentence(self):
        text = (
            "The strategy sets three priorities for the year.\n\n"
            "- Reduce onboarding time from ten days to three by automating setup.\n"
            "- Move the reporting pipeline to the shared platform.\n"
            "- Retire the legacy export job once the new pipeline is verified.\n\n"
            "Each priority has a named owner."
        )
        segs = self.m.split_sentences(text)
        self.assertGreaterEqual(len(segs), 5, "list items must be separate units")
        longest = max(len(self.m.words_of(s)) for s in segs)
        self.assertLess(longest, 25, "no unit should absorb the whole list")

    def test_hard_wrapped_prose_joined(self):
        # A single sentence hard-wrapped across lines is one unit, not three.
        text = "The board approved the budget\nafter a short discussion\nin March."
        segs = self.m.split_sentences(text)
        self.assertEqual(len(segs), 1)


class ConfigTuning(unittest.TestCase):
    def setUp(self):
        self.m = load_module()

    def test_threshold_override(self):
        self.m.apply_config({"thresholds": {"fk_grade_max": 1.0}})
        r = self.m.evaluate(read("sample_after.txt"))
        self.assertFalse(r["passed"], "an impossible grade ceiling should fail a clean text")

    def test_hype_add(self):
        self.m.apply_config({"hype_add": ["widget"]})
        r = self.m.evaluate("The widget is ready.")
        self.assertIn("widget", r["details"]["hype"])

    def test_underscore_ignored_keys(self):
        # Keys starting with "_" must not raise or change behaviour.
        self.m.apply_config({"_comment": "note", "hype_add": []})
        r = self.m.evaluate("A plain sentence.")
        self.assertTrue(r["passed"])


if __name__ == "__main__":
    unittest.main()

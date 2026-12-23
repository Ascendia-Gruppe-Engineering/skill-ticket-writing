"""Tests for the ticket language checker.

Run from the repo root with:  python -m unittest discover -s tests -v
"""

import importlib.util
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), "plugin", "skills", "ticket-writing")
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

    def test_rough_drafts_flag_wording(self):
        for name in ("sample_before.txt", "jira_before.txt"):
            with self.subTest(name=name):
                report = self.m.evaluate(read(name))
                self.assertFalse(report["passed"])
                self.assertIn("seamless", report["details"]["hype"])
                self.assertFalse(report["checks"]["no 'shall'"])

    def test_rewrites_pass(self):
        for name in ("sample_after.txt", "jira_after.txt"):
            with self.subTest(name=name):
                self.assertTrue(self.m.evaluate(read(name))["passed"])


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

    def test_each_acceptance_criterion_counts_as_a_sentence(self):
        for bullet in ("- ", "- [ ] "):
            with self.subTest(bullet=bullet):
                text = (
                    f"{bullet}The filter stays on Paid\n"
                    f"{bullet}The list shows only paid invoices"
                )
                report = self.m.evaluate(text)
                self.assertEqual(report["summary"]["sentences"], 2)

    def test_bold_lead_in_does_not_fuse_sentences(self):
        """A markdown bold clause ending a sentence must not swallow the next."""
        text = (
            "**The fix is one unset, and its size is the decision.** "
            "We tested eight other variables one at a time."
        )
        segs = self.m.split_sentences(text)
        self.assertEqual(len(segs), 2, f"bold lead-in fused the pair: {segs}")
        longest = max(len(self.m.words_of(s)) for s in segs)
        self.assertLess(longest, 15, "neither half should carry the other's words")

    def test_emphasis_variants_split(self):
        for closer in ("**", "*", "_", "`", '"', ")"):
            with self.subTest(closer=closer):
                text = f"One sentence ends here.{closer} Another begins here."
                self.assertEqual(len(self.m.split_sentences(text)), 2)

    def test_table_row_is_split_per_cell(self):
        text = "| the state bucket reports no versioning status at all | preflight check 4 | it fails closed |"
        segs = self.m.split_sentences(text)
        self.assertGreaterEqual(len(segs), 3, f"cells must be separate units: {segs}")
        longest = max(len(self.m.words_of(s)) for s in segs)
        self.assertLess(longest, 12, "no cell should absorb the whole row")

    def test_table_separator_row_is_dropped(self):
        segs = self.m.split_sentences("| a | b |\n| --- | --- |\n| c | d |")
        self.assertNotIn("---", " ".join(segs))
        self.assertEqual(sorted(segs), ["a", "b", "c", "d"])

    def test_fenced_code_is_skipped(self):
        text = (
            "Prose before the block.\n"
            "\n"
            "```python\n"
            "def f(a, b, c, d, e, f, g, h, i, j, k, l, m, n, o, p, q, r, s, t, u):\n"
            "    return a\n"
            "```\n"
            "\n"
            "Prose after the block.\n"
        )
        segs = self.m.split_sentences(text)
        self.assertEqual(segs, ["Prose before the block.", "Prose after the block."])

    def test_tilde_fence_is_skipped(self):
        text = "Before.\n\n~~~\nnot prose at all here\n~~~\n\nAfter.\n"
        self.assertEqual(self.m.split_sentences(text), ["Before.", "After."])

    def test_indented_code_at_paragraph_boundary_is_skipped(self):
        text = (
            "The command is:\n"
            "\n"
            "    mock_provider \"hcloud\" { defaults = { id = \"4242\" } }\n"
            "\n"
            "That block is not a sentence.\n"
        )
        segs = self.m.split_sentences(text)
        self.assertEqual(segs, ["The command is:", "That block is not a sentence."])

    def test_indented_continuation_is_still_prose(self):
        """Guard the fix above: wrapped prose must not be mistaken for code."""
        text = "A sentence that wraps across\n    two lines with an indent."
        self.assertEqual(
            self.m.split_sentences(text),
            ["A sentence that wraps across two lines with an indent."],
        )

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

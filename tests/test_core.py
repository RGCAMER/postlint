import os
import unittest

from postlint.core import lint, load_rules, summarize

RULES = load_rules()
EX = os.path.join(os.path.dirname(__file__), "..", "examples")


def codes(text, platform):
    return {c for _, c, _ in lint(text, platform, RULES)}


class LintTests(unittest.TestCase):
    def test_good_post_passes(self):
        text = open(os.path.join(EX, "good.txt"), encoding="utf-8").read().strip()
        self.assertEqual(summarize(lint(text, "tiktok", RULES)), "pass")

    def test_bad_post_fails(self):
        text = open(os.path.join(EX, "bad.txt"), encoding="utf-8").read().strip()
        c = codes(text, "tiktok")
        for expected in ("engagement-bait", "too-many-hashtags", "link-in-caption",
                         "phone-in-caption", "weak-hook", "shouting", "punctuation-spam",
                         "duplicate-hashtag"):
            self.assertIn(expected, c)

    def test_x_length_limit(self):
        self.assertIn("too-long", codes("a" * 281, "x"))
        self.assertNotIn("too-long", codes("a" * 280, "x"))

    def test_links_allowed_on_x(self):
        self.assertNotIn("link-in-caption", codes("read this https://example.com", "x"))

    def test_empty(self):
        self.assertEqual(lint("  ", "x", RULES)[0][1], "empty")

    def test_unknown_platform(self):
        with self.assertRaises(KeyError):
            lint("hi", "myspace", RULES)

    def test_arabic_hashtags_counted(self):
        self.assertIn("too-many-hashtags", codes("مرحبا #توثيق #حماية #حسابات #تيك", "x"))


if __name__ == "__main__":
    unittest.main()

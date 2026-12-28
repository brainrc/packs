"""scripts/sync_pstack.py: name rewrites stay idempotent and keep slash commands intact."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("sync_pstack", ROOT / "scripts/sync_pstack.py")
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


class RewriteTest(unittest.TestCase):
    names = ["how", "architect", "poteto-mode", "principle-prove-it-works", "poteto-agent"]

    def test_rewrites_links_slash_commands_and_mentions(self):
        text = (
            "Read [`architect`](../architect/SKILL.md) or `/how`. "
            "Run the **principle-prove-it-works** skill. Spawn `poteto-agent`."
        )
        got = sync.rewrite_names(text, self.names)
        self.assertIn("../brainrc-pstack-architect/SKILL.md", got)
        self.assertIn("/brainrc-pstack-how", got)
        self.assertIn("brainrc-pstack-principle-prove-it-works", got)
        self.assertIn("`brainrc-pstack-poteto-agent`", got)

    def test_second_rewrite_changes_nothing(self):
        text = "Use `/architect` and the **how** skill, then `/poteto-mode`."
        once = sync.rewrite_names(text, self.names)
        twice = sync.rewrite_names(once, self.names)
        self.assertEqual(once, twice)
        self.assertNotIn("brainrc-pstack-brainrc-pstack-", twice)

    def test_short_english_words_stay_in_prose(self):
        text = 'Use why for motivation. Explain how the code works.'
        self.assertEqual(sync.rewrite_names(text, self.names), text)

    def test_long_principle_name_fits_validate(self):
        name = sync.prefixed("principle-separate-before-serializing-shared-state")
        self.assertLessEqual(len(name), 64)
        self.assertTrue(name.startswith("brainrc-pstack-"))

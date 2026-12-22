"""The pack's [scope] really turns its guard rules on: each rule's first sample, run through core's
hook in a clone the scope names, gets the rule's decision. Samples alone don't apply [scope]."""
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from brainrc import config, guard
from brainrc.sources import load_pack
from brainrc.testing import bash, run_hook

PACK = Path(__file__).resolve().parent.parent
HOOK = config.REPO / "overrides" / "claude" / "hooks" / "guard_outward.py"
# One repository in scope from the plan, cloned both ways people clone it.
REMOTES = ["git@github.com:acme/storefront.git", "https://github.com/acme/storefront.git"]


class ScopeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.addClassCleanup(shutil.rmtree, cls.tmp)
        cls.pack = load_pack(PACK)
        (cls.tmp / "guard-rules.json").write_text(guard.render([cls.pack]))
        env = mock.patch.dict(os.environ, {"BRAINRC_HOME": str(cls.tmp)})
        env.start()
        cls.addClassCleanup(env.stop)

    def clone(self, url):
        repo = Path(tempfile.mkdtemp(dir=self.tmp))
        (repo / ".git").mkdir()
        (repo / ".git" / "config").write_text(f'[remote "origin"]\n\turl = {url}\n')
        return repo

    def test_each_rule_decides_its_first_sample_in_scope(self):
        for url in REMOTES:
            repo = self.clone(url)
            for action in ("deny", "ask"):
                for rule in self.pack.meta.get("guard", {}).get(action, []):
                    if "match" in rule:  # a command
                        payload = bash(rule["samples"][0])
                    elif "tool" in rule:  # an MCP tool, named by its first sample
                        payload = {"tool_name": rule["samples"][0], "tool_input": {}}
                    else:
                        continue  # path and host rules are for the OS sandbox
                    with self.subTest(remote=url, rule=rule.get("match") or rule["tool"]):
                        self.assertEqual(run_hook(HOOK, dict(payload, cwd=str(repo))), action)

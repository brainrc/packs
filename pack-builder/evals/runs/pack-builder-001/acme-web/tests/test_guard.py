"""The pack's guard rules against core's guard: each risky command, and the near miss it lets through."""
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


class GuardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.addClassCleanup(shutil.rmtree, cls.tmp)
        (cls.tmp / "guard-rules.json").write_text(guard.render([load_pack(PACK)]))
        cls.repo = cls.tmp / "app"  # a repository the pack's [scope] matches
        (cls.repo / ".git").mkdir(parents=True)
        (cls.repo / ".git" / "config").write_text('[remote "origin"]\n\turl = git@github.com:acme/storefront.git\n')
        env = mock.patch.dict(os.environ, {"BRAINRC_HOME": str(cls.tmp)})
        env.start()
        cls.addClassCleanup(env.stop)

    def verdict(self, command):
        return run_hook(HOOK, dict(bash(command), cwd=str(self.repo)))

    def test_a_production_deploy_is_refused(self):
        self.assertEqual(self.verdict("acme-deploy prod"), "deny")
        self.assertIsNone(self.verdict("acme-deploy staging"))

    def test_psql_against_production_asks_first(self):
        self.assertEqual(self.verdict("psql -h orders-db.prod.acme.example orders"), "ask")
        self.assertIsNone(self.verdict("psql -h orders-db.staging.acme.example orders"))

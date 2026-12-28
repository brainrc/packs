"""scripts/sync_pstack.py: name rewrites stay idempotent and keep slash commands intact."""
import importlib.util
import io
import shutil
import tarfile
import tempfile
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


def _tar_with_link(kind: str) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tar:
        payload = b"ok\n"
        info = tarfile.TarInfo("pstack/plugin.json")
        info.size = len(payload)
        tar.addfile(info, io.BytesIO(payload))
        link = tarfile.TarInfo("pstack/escape")
        if kind == "symlink":
            link.type = tarfile.SYMTYPE
            link.linkname = "/tmp/outside"
        else:
            link.type = tarfile.LNKTYPE
            link.linkname = "pstack/plugin.json"
        tar.addfile(link)
    return buf.getvalue()


class ExtractTarTest(unittest.TestCase):
    def _reject(self, kind: str) -> None:
        raw = _tar_with_link(kind)
        dest = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, dest, True)
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r") as tar:
            with self.assertRaises(sync.Error) as raised:
                sync.extract_tar(tar, dest)
        self.assertIn("refusing tar link", str(raised.exception))
        self.assertFalse((dest / "pstack" / "escape").exists())

    def test_rejects_symlink(self):
        self._reject("symlink")

    def test_rejects_hardlink(self):
        self._reject("hardlink")


class WorkflowTest(unittest.TestCase):
    def test_sync_workflow_writes_a_flat_changelog_fragment(self):
        text = (ROOT / ".github/workflows/sync-pstack.yml").read_text(encoding="utf-8")
        self.assertIn('python-version: "3.12"', text)
        self.assertIn('changelog.d/sync-pstack-{version}.md', text)
        self.assertNotIn('changelog.d/{branch}.md', text)
        self.assertIn("gh\", \"pr\", \"list\"", text)
        self.assertIn("remote_sha = remote.stdout.strip().split()[0]", text)
        self.assertIn('--force-with-lease={branch}:{remote_sha}', text)

"""scripts/packs.py: the changelog check and the release fold, and release.yml's shape."""
import contextlib
import importlib.util
import io
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("packs_script", ROOT / "scripts/packs.py")
packs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(packs)


def quiet(fn, *args, **kwargs):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = fn(*args, **kwargs)
    return code, buf.getvalue()


class RepoTest(unittest.TestCase):
    def test_the_committed_repo_passes_check(self):
        self.assertEqual(packs.check(ROOT), [])

    def test_every_pack_pins_the_pack_api(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        for name, pin in (("ok", 'requires_api = "^1.2"'), ("old", 'requires_core = ">=0.8, <0.9"'),
                          ("next", 'requires_api = "^2"')):
            (tmp / name).mkdir()
            (tmp / name / "pack.toml").write_text(f'name = "{name}"\n{pin}\n')
        errors = packs.pin_errors(tmp)
        self.assertEqual([e.split(":")[0] for e in errors], ["old/pack.toml"])
        self.assertIn('requires_api = "^1"', errors[0])

    def test_release_runs_on_merge_and_by_hand(self):
        text = (ROOT / ".github/workflows/release.yml").read_text()
        self.assertIn("push:\n    branches: [main]", text)
        self.assertIn("workflow_dispatch:", text)
        self.assertIn("python3 scripts/packs.py release", text)
        self.assertIn("gh workflow run sign.yml", text)

    def test_release_tags_only_what_validate_passed(self):
        release = (ROOT / ".github/workflows/release.yml").read_text()
        self.assertIn("uses: ./.github/workflows/validate.yml", release)
        self.assertIn("needs: validate", release)
        self.assertIn('[ "$(git rev-parse HEAD)" = "$GITHUB_SHA" ]', release)
        self.assertIn("workflow_call:", (ROOT / ".github/workflows/validate.yml").read_text())

    def test_a_failed_signing_run_is_started_again(self):
        release = (ROOT / ".github/workflows/release.yml").read_text()
        self.assertIn('select(.status != "completed" or .conclusion == "success")', release)


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        for name in ("VERSION", "CHANGELOG.md"):
            shutil.copy2(ROOT / name, self.root / name)
        (self.root / "changelog.d").mkdir()

    def fragment(self, name: str, text: str) -> None:
        (self.root / "changelog.d" / name).write_text(text)

    def test_release_folds_fragments_by_the_largest_bump(self):
        major, minor, _ = packs.version(self.root)
        self.fragment("a.md", "---\nbump: patch\n---\n- A fix.\n")
        self.fragment("b.md", "---\nbump: minor\n---\n- A removed skill.\n")
        code, out = quiet(packs.cmd_release, self.root)
        self.assertEqual(code, 0, out)
        new = f"{major}.{minor + 1}.0"
        self.assertEqual((self.root / "VERSION").read_text().strip(), new)
        notes = packs.release_notes((self.root / "CHANGELOG.md").read_text(), new)
        self.assertEqual(notes, "- A fix.\n- A removed skill.")
        self.assertEqual(list((self.root / "changelog.d").glob("*.md")), [])
        self.assertEqual(packs.check(self.root), [])

    def test_no_fragments_releases_nothing(self):
        before = (self.root / "VERSION").read_text(), (self.root / "CHANGELOG.md").read_text()
        code, out = quiet(packs.cmd_release, self.root)
        self.assertEqual(code, 0, out)
        self.assertIn("nothing to release", out)
        after = (self.root / "VERSION").read_text(), (self.root / "CHANGELOG.md").read_text()
        self.assertEqual(after, before)

    def test_the_readme_is_not_a_fragment(self):
        (self.root / "changelog.d" / "README.md").write_text("# Changelog fragments\n")
        code, out = quiet(packs.cmd_release, self.root)
        self.assertIn("nothing to release", out)
        self.assertTrue((self.root / "changelog.d" / "README.md").is_file())

    def test_dry_run_writes_nothing(self):
        self.fragment("a.md", "---\nbump: patch\n---\n- A fix.\n")
        before = (self.root / "VERSION").read_text()
        code, out = quiet(packs.cmd_release, self.root, dry_run=True)
        self.assertEqual(code, 0, out)
        self.assertIn("Would release", out)
        self.assertEqual((self.root / "VERSION").read_text(), before)
        self.assertTrue((self.root / "changelog.d" / "a.md").is_file())

    def test_a_bad_fragment_fails_check_and_release(self):
        self.fragment("bad.md", "---\nbump: huge\n---\n- X.\n")
        self.assertTrue(any("`bump` must be one of" in e for e in packs.check(self.root)))
        code, out = quiet(packs.cmd_release, self.root)
        self.assertEqual(code, 1, out)
        self.assertTrue((self.root / "changelog.d" / "bad.md").is_file())

    def test_a_fragment_without_a_bullet_fails(self):
        self.fragment("prose.md", "---\nbump: patch\n---\nJust prose.\n")
        self.assertTrue(any("changelog bullet" in e for e in packs.check(self.root)))

    def test_changelog_must_match_version(self):
        (self.root / "VERSION").write_text("9.9.9\n")
        self.assertTrue(any("doesn't match VERSION" in e for e in packs.check(self.root)))

    def test_notes_need_a_whole_version(self):
        code, out = quiet(packs.cmd_notes, "0.2", self.root)
        self.assertEqual(code, 1, out)
        self.assertIn("not MAJOR.MINOR.PATCH", out)

    def test_notes_print_one_section(self):
        code, out = quiet(packs.cmd_notes, "0.1.0", self.root)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.strip(), "- The nine official packs (#1).")


if __name__ == "__main__":
    unittest.main()

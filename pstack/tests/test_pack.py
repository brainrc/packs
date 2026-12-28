"""This pack's own tests: `brainrc validate --pack <folder>` runs them (`test` in pack.toml), with
brainrc on the path. They keep the README's numbers and the permission manifest honest."""
import os
import re
import tomllib
import unittest
from pathlib import Path

from brainrc import permissions, tokens
from brainrc.sources import frontmatter, load_pack, skills

PACK = Path(__file__).resolve().parent.parent
TEXT = {".md", ".toml", ".json", ".yaml", ".yml", ".py", ".txt"}
SECRET = re.compile(r"(?i)\b(?:password|passwd|secret|token|api[_-]?key)\b\s*[:=]\s*[\"']?[\w/+.=-]{12,}")
SKIP = {"node_modules", "venv", "__pycache__"}
PREFIX = "brainrc-pstack-"


def text_files():
    for root, dirs, names in os.walk(PACK):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not d.startswith("."))
        for name in sorted(names):
            if Path(name).suffix in TEXT:
                yield Path(root, name)


def read_toml(name: str) -> dict:
    return tomllib.loads((PACK / name).read_text(encoding="utf-8"))


class RulesTest(unittest.TestCase):
    def test_rules_stay_short(self):
        for rule in sorted((PACK / "rules").glob("*.md")):
            lines = [line for line in rule.read_text(encoding="utf-8").splitlines() if line.strip()]
            self.assertLessEqual(len(lines), 30, f"{rule.name}: move the detail into a skill")


class SecretsTest(unittest.TestCase):
    def test_no_secret_values(self):
        for path in text_files():
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if SECRET.search(line):
                    self.fail(f"{path.relative_to(PACK).as_posix()}:{n} looks like a secret")


class ManifestTest(unittest.TestCase):
    def test_the_permission_manifest_matches_the_pack(self):
        src = load_pack(PACK)
        got = permissions.of_pack(src, permissions.user_items(src), hooks=True, mcp=True)
        want = {k: v for k, v in read_toml("permissions.toml").items() if v}
        self.assertEqual(want, got, "update permissions.toml to what the pack grants")

    def test_the_readme_states_the_token_cost(self):
        total, _ = tokens.always_tokens(load_pack(PACK))
        readme = (PACK / "README.md").read_text(encoding="utf-8")
        meta = read_toml("pack.toml")
        self.assertEqual(meta["max_always_tokens"], total)
        self.assertIn(f"about {total} tokens", readme, "update the token cost in README.md")
        self.assertIn(f"max_always_tokens = {total}", readme)


class EvalsTest(unittest.TestCase):
    def test_every_skill_has_a_case_that_loads_it_and_one_that_must_not(self):
        names = {p.name for p in skills(load_pack(PACK))
                 if frontmatter(p / "SKILL.md").get("disable-model-invocation") != "true"}
        if not names:
            return
        cases = read_toml("evals/triggers.toml")["case"]
        for name in sorted(names):
            with self.subTest(name):
                self.assertTrue(any(name in c.get("expect", []) for c in cases), "no case expects it")
                self.assertTrue(any(name in c.get("forbid", []) for c in cases), "no near miss forbids it")


class SyncTest(unittest.TestCase):
    def test_pack_identity_and_upstream_pin(self):
        meta = read_toml("pack.toml")
        lock = read_toml("upstream.lock")
        self.assertEqual(meta["name"], "pstack")
        self.assertEqual(meta["id"], "brainrc/pstack")
        self.assertEqual(meta["prefix"], PREFIX)
        self.assertEqual(lock["version"], "0.15.51")
        self.assertEqual(lock["commit"], "aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb")
        license_text = (PACK / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("Copyright (c) 2026 Lauren Tan", license_text)
        readme = (PACK / "README.md").read_text(encoding="utf-8")
        self.assertIn("Lauren Tan", readme)
        self.assertIn("MIT", readme)

    def test_skills_and_agents_use_the_pack_prefix(self):
        skill_names = sorted(p.name for p in (PACK / "skills").iterdir() if p.is_dir())
        self.assertTrue(skill_names)
        for name in skill_names:
            self.assertTrue(name.startswith(PREFIX), name)
            fm = frontmatter(PACK / "skills" / name / "SKILL.md")
            self.assertEqual(fm.get("name"), name)
            for key in ("icon", "color", "paths"):
                self.assertNotIn(key, fm, f"{name} still has Cursor field {key}")
        agents = sorted((PACK / "agents").glob("*.md"))
        self.assertEqual([p.name for p in agents],
                         ["brainrc-pstack-comment-sicko.md", "brainrc-pstack-poteto-agent.md"])
        for path in agents:
            self.assertTrue(path.stem.startswith(PREFIX), path.name)
            self.assertEqual(frontmatter(path).get("name"), path.stem)

    def test_poteto_mode_is_user_invoked_only(self):
        fm = frontmatter(PACK / "skills/brainrc-pstack-poteto-mode/SKILL.md")
        self.assertEqual(fm.get("disable-model-invocation"), "true")
        for skill in skills(load_pack(PACK)):
            if skill.name == "brainrc-pstack-poteto-mode":
                continue
            other = frontmatter(skill / "SKILL.md")
            self.assertNotEqual(other.get("disable-model-invocation"), "true", skill.name)


if __name__ == "__main__":
    unittest.main()

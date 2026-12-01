"""The pack-builder skill's own shape: a thin SKILL.md, a plan template with every section the plan
needs, and the approval stop before anything is written (#168)."""
import re
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "brainrc-pack-builder"
SECTIONS = ("Identity", "Sources", "Rules (every session)", "Domain rows", "Facts topics", "Tripwires",
            "Guard rules", "Connector", "Scope", "Gates", "Context cost", "Open questions")


def read(rel: str) -> str:
    return (SKILL / rel).read_text(encoding="utf-8")


class SkillTest(unittest.TestCase):
    def test_skill_md_stays_thin(self):
        # Its body loads whenever the skill does; the detail lives in references/.
        lines = [line for line in read("SKILL.md").splitlines() if line.strip()]
        self.assertLessEqual(len(lines), 60, "move the detail into references/")

    def test_every_reference_is_linked_from_skill_md(self):
        linked = set(re.findall(r"\(references/([\w.-]+\.md)\)", read("SKILL.md")))
        on_disk = {p.name for p in (SKILL / "references").glob("*.md")}
        self.assertEqual(on_disk, linked)

    def test_the_plan_template_has_every_section(self):
        template = read("references/plan.md").split("```markdown", 1)[1].split("\n```", 1)[0]
        headings = re.findall(r"^## (.+)$", template, re.M)
        self.assertEqual(list(SECTIONS), headings)

    def test_every_section_has_a_rule(self):
        # Each template section but the last two says what it must meet.
        rules = read("references/plan.md").split("## What each section must meet", 1)[1]
        for section in SECTIONS[:-2]:
            with self.subTest(section):
                self.assertIn(f"- **{section.split(' (')[0]}.**", rules)

    def test_the_naming_check_builds_the_whole_pack(self):
        # With --yes, a flag left out falls back to every enabled harness and no tickets, and step 4
        # hands this command over, without --dry-run, to start the pack.
        command = re.search(r"Naming check: `(brainrc new pack [^`]+)`", read("references/plan.md")).group(1)
        for flag in ("--to", "--id", "--prefix", "--description", "--harness", "--ticket", "--refs", "--host",
                     "--yes", "--dry-run"):
            with self.subTest(flag):
                self.assertIn(flag, command)
        self.assertIn("without `--dry-run`", read("SKILL.md"))

    def test_the_description_is_single_quoted_and_runs_nothing(self):
        # The dry run comes before approval: a description in double quotes would run $(...) or
        # backticks copied from the files it read.
        plan = read("references/plan.md")
        command = re.search(r"Naming check: `(brainrc new pack [^`]+)`", plan).group(1)
        self.assertIn("--description '<description>'", command)
        self.assertNotIn('"', command)
        self.assertIn("in your own words", plan)

    def test_it_stops_for_approval_before_writing(self):
        text = read("SKILL.md")
        approval = text.index("## ⛔ Approval")
        self.assertIn("write no file", text[approval:].split("\n## ")[0].lower())
        self.assertLess(text.index("## 3. Write the pack plan"), approval)

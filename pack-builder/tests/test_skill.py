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


def flat(text: str) -> str:
    """The text with every run of whitespace as one space, so rewrapping a line keeps a phrase."""
    return " ".join(text.split())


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
        self.assertIn("without `--dry-run`", flat(read("SKILL.md")))

    def test_every_value_is_single_quoted_and_runs_nothing(self):
        # The dry run comes before approval: an unquoted or double-quoted value would let the shell
        # run $(...) or backticks copied from the files it read.
        plan = read("references/plan.md")
        command = re.search(r"Naming check: `(brainrc new pack [^`]+)`", plan).group(1)
        words = re.findall(r"'[^']*'|\S+", command.replace("[", " ").replace("]", " "))
        values = [w for w in words[3:] if not w.startswith("--")]
        # name, folder, ID, prefix, description, harness, ticket, refs and host
        self.assertEqual(len(values), 9, values)
        for value in values:
            with self.subTest(value):
                self.assertRegex(value, r"^'[^'\"$`\\]*'$")
        self.assertIn("every value goes in single quotes", flat(plan))
        self.assertIn("in your own words", flat(plan))

    def test_it_stops_for_approval_before_writing(self):
        text = read("SKILL.md")
        approval = text.index("## ⛔ Approval")
        self.assertIn("write no file", flat(text[approval:].split("\n## ")[0].lower()))
        self.assertLess(text.index("## 3. Write the pack plan"), approval)


class GenerateTest(unittest.TestCase):
    """#169: the commands generate.md runs write only inside the new pack's folder."""

    def commands(self):
        text = read("references/generate.md")
        blocks = re.findall(r"```bash\n(.*?)```", text, re.S)
        joined = "\n".join(blocks).replace("\\\n", " ")
        return [line.split("#")[0].strip() for line in joined.splitlines() if line.split("#")[0].strip()]

    def test_it_runs_only_brainrc(self):
        for command in self.commands():
            with self.subTest(command):
                self.assertTrue(command.startswith("brainrc "), command)
                self.assertNotIn("--enable", command)
                self.assertNotRegex(command, r"^brainrc (apply|install|update|add|init)\b")

    def test_every_write_names_the_pack_folder(self):
        writes = [c for c in self.commands() if re.match(r"brainrc (new|import)\b", c)]
        self.assertTrue(writes)
        for command in writes:
            with self.subTest(command):
                self.assertRegex(command, r"--(to|pack) '<folder>")

    def test_every_brainrc_command_is_in_a_bash_block(self):
        # The checks above read only bash blocks, so a command left inline would go unchecked.
        commands = self.commands()
        for start in ("brainrc new pack", "brainrc import", "brainrc new rule", "brainrc new skill",
                      "brainrc audit-facts", "brainrc validate"):
            with self.subTest(start):
                self.assertTrue(any(c.startswith(start) for c in commands), start)
        prose = re.sub(r"```.*?```", "", read("references/generate.md"), flags=re.S)
        self.assertNotRegex(prose, r"`brainrc [^`]*'")  # an inline command with a value to fill

    def test_gatework_off_is_planned_and_its_warning_expected(self):
        self.assertIn("- Gatework: <on | off | on, not fetched yet>", read("references/plan.md"))
        self.assertIn("no enabled pack reads [extensions] `gatework`", flat(read("references/generate.md")))

    def test_validate_runs_on_the_pack_without_fetching(self):
        self.assertIn("brainrc validate --pack '<folder>'", self.commands())
        self.assertNotIn("--fetch-defaults", read("references/generate.md"))

# Generate the pack from an approved plan

Work only inside the folder the plan names (`<folder>` below). Read their files as before, but
write, move and delete nothing outside `<folder>`: not their instruction files, not
`packs.local.toml` (so never pass `--enable`), not `$BRAINRC_HOME`. Run only the `brainrc`
commands below, with every value in single quotes and none holding `'`, `"`, `$`, `` ` `` or
`\`, as in the plan's naming check; if a step needs anything else, stop and ask.

## 1. Start the pack
The command from the plan's naming check, without `--dry-run`:

```bash
brainrc new pack '<name>' --to '<folder>' --id '<owner>/<name>' --prefix '<prefix>-' \
  --description '<description>' --harness '<tools>' --ticket '<github|jira|local|none>' \
  [--refs '<REF-*>'] [--host '<jira site>'] --yes
```

It writes `pack.toml`, a first rule, the `<prefix>facts` skill, `tripwires.toml`, tests, a README,
`AGENTS.md`, CI and pre-commit files, and checks the pack.
It pins `requires_api = "^1"`; raise it to `"^1.1"`, the pack API that added its dated facts, or to
`"^1.2"` once the pack has `[[claims]]`.

## 2. Import the sources the plan imports
`brainrc import` won't write into a pack that has files, so import into a folder inside the pack,
then move what it wrote:

```bash
brainrc import '<file>' ... --to '<folder>/.import' --name '<name>' --prefix '<prefix>-'
```

- Move each `rules/NN-*.md` the plan keeps into `<folder>/rules/`, renumbered after the rules
  there (20, 30, ...). Cut the parts the plan leaves in the repository.
- Move `skills/*` into `<folder>/skills/`, and copy any `[[extensions.gatework.domains]]` row from
  `.import/pack.toml` into `<folder>/pack.toml`.
- Delete `<folder>/.import`.

Each imported rule starts with a comment naming the file and lines it came from. Keep it, with
the path shortened to the file's place in its repository (`from CLAUDE.md, lines 3-4`), so the
pack doesn't carry the layout of their machine.

## 3. Rules and domain skills
- A rule the plan lists that wasn't imported: `brainrc new rule '<name>' --pack '<folder>'
  --yes`, then replace its body. Keep each rule a few lines; it loads in every session.
- A domain row: `brainrc new skill '<name>' --pack '<folder>' --domain '<glob>,<glob>' --description
  '<what it does and when to use it>' --yes`. It writes the skill and the row. Fill its four
  sections from the plan and the sources: Validate (the offline commands), Conventions, Review
  checklist, Never without approval. A row that says to enable an official pack gets no skill:
  list it in the README's "Use it" section instead.
- Add each new skill to the README's table of what's in the pack.

## 4. Facts
In `skills/<prefix>facts/`:
- One reference per topic in the plan, from the template `new pack` wrote. Delete the template
  topics the plan doesn't list, and keep SKILL.md's table to the topics there are.
- Each fact is one line and names where it's checked. Set `verified:` to today only for facts you
  checked against their source today (the files you read, or their answer); otherwise ask the
  owner to check it, and say so in the report. Set `owner:` from the plan.
- For each audit claim in the plan, a `[[claims]]` entry in `pack.toml` with the plan's check
  command ([auditing facts](https://github.com/brainrc/brainrc/blob/main/docs/packs.md#auditing-facts)).
  Run `brainrc audit-facts --pack '<folder>' --list`, which runs nothing; the audit itself makes
  network lookups, so leave it to them.

## 5. Tripwires and guard rules
- Add each tripwire from the plan to `tripwires.toml`. A message may name the old value only on a
  line the `allow` pattern matches, or the pack trips its own wire.
- Add each guard rule to `pack.toml` as `[[guard.deny]]` or `[[guard.ask]]` with `match`, `tool`,
  `path` or `host`, `reason` and any `scope`, and the scope table from the plan as `[scope]`.
- Test each rule against core's guard, the risky command and its near miss, in
  `tests/test_guard.py`:

```python
import os, tempfile, unittest
from pathlib import Path

from brainrc import config, guard
from brainrc.sources import load_pack
from brainrc.testing import bash, run_hook

PACK = Path(__file__).resolve().parent.parent
HOOK = config.REPO / "overrides" / "claude" / "hooks" / "guard_outward.py"


class GuardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        (cls.tmp / "guard-rules.json").write_text(guard.render([load_pack(PACK)]))
        cls.repo = cls.tmp / "app"  # a repository the pack's [scope] matches
        (cls.repo / ".git").mkdir(parents=True)
        (cls.repo / ".git" / "config").write_text('[remote "origin"]\n\turl = <a remote in scope>\n')
        os.environ["BRAINRC_HOME"] = str(cls.tmp)

    def verdict(self, command):
        return run_hook(HOOK, dict(bash(command), cwd=str(self.repo)))

    def test_the_risky_command_and_its_near_miss(self):
        self.assertEqual(self.verdict("<the risky command>"), "deny")  # or "ask"
        self.assertIsNone(self.verdict("<its near miss>"))
```

## 6. Connector, scope and gates
`new pack` wrote `[extensions.gatework.ticket]` from `--ticket`; add `instructions` if the plan
has any. Add each gate as a line of `deliver_checks` under `[extensions.gatework]`.

## 7. Validate until clean
```bash
brainrc validate --pack '<folder>'
```
Repeat until it exits 0 and prints no `WARN` and no `ERROR`. Fix the pack, never the check: don't
delete a test, a tripwire or a fact to make it pass. A warning that the default packs aren't
fetched means brainrc hasn't run `apply` on this machine: say so and stop rather than work around
it. If the same error survives three fixes, stop and show it.

## 8. Report
What was written (files, always-loaded tokens), the facts still to verify and by whom, and how to
enable it, which they do themselves:

```toml
# packs.local.toml
[<name>]
path = "<folder>"
```

# Generate the pack from an approved plan

Work only inside the folder the plan names (`<folder>` below). Read their files as before.
Inside `<folder>`, write, edit, move and delete files as the steps say. Outside it, change
nothing: not their instruction files, not `packs.local.toml` (so never pass `--enable`), not
`$BRAINRC_HOME`. The only commands you run are the `brainrc` commands below, with every value in
single quotes and none holding `'`, `"`, `$`, `` ` `` or `\`, as in the plan's naming check; if a
step needs another command, stop and ask.

## 1. Start the pack
The command from the plan's naming check, without `--dry-run`:

```bash
brainrc new pack '<name>' --to '<folder>' --id '<owner>/<name>' --prefix '<prefix>-' \
  --description '<description>' --harness '<tools>' --ticket '<github|jira|local|none>' \
  [--refs '<REF-*>'] [--host '<jira site>'] --yes
```

It writes `pack.toml`, a first rule, the `<prefix>facts` skill, `tripwires.toml`, tests, a README,
`AGENTS.md`, CI and pre-commit files, and checks the pack. If it warns that a default pack
`isn't fetched yet`, Gatework's state changed since the plan: stop here and tell them, before
anything else is written. With Gatework off, it also prints the warning § 7 expects.
It pins `requires_api = "^1"`; raise it to `"^1.1"`, the pack API that added its dated facts,
`"^1.2"` once the pack has `[[claims]]`, or `"^1.4"` once a guard rule has `samples` (§ 5).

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

Run it only on the sources the plan imports. A source the plan copies by hand (an `@path` they
said no to, a file it takes a few lines from) never goes through `brainrc import`, which would
read all of it and what it imports.

Each imported rule starts with a comment naming the file and lines it came from. Keep it, with
the path shortened to the file's place in its repository (`from CLAUDE.md, lines 3-4`), so the
pack doesn't carry the layout of their machine.

## 3. Rules and domain skills
A rule the plan lists that wasn't imported, then each domain row:

```bash
brainrc new rule '<name>' --pack '<folder>' --yes
brainrc new skill '<name>' --pack '<folder>' --domain '<glob>,<glob>' \
  --description '<what it does and when to use it>' --yes
```

- Replace each new rule's body. Keep each rule a few lines; it loads in every session.
- `new skill --domain` writes the skill and its row. Fill its four sections from the plan and the
  sources: Validate (the offline commands), Conventions, Review checklist, Never without approval.
  A row that says to enable an official pack gets no skill: list it in the README's "Use it"
  section instead.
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
  List them with the command below, which runs no check; the audit itself makes network lookups,
  so leave it to them.

```bash
brainrc audit-facts --pack '<folder>' --list
```

## 5. Tripwires and guard rules
- Add each tripwire from the plan to `tripwires.toml`. A message may name the old value only on a
  line the `allow` pattern matches, or the pack trips its own wire.
- Add each guard rule to `pack.toml` as `[[guard.deny]]` or `[[guard.ask]]` with `match`, `tool`,
  `path` or `host`, `reason` and any `scope`, and the scope table from the plan as `[scope]`.
- Give each `match` and `tool` rule `samples` and `near_misses`: at least one risky command (or MCP
  tool name) it must match and one near miss it must not, each a single simple command
  ([guard rules](https://github.com/brainrc/brainrc/blob/main/docs/packs.md#guard-rules)).
  `validate` runs them through core's guard and fails when one is decided the other way. Raise
  `requires_api` to `"^1.4"`, the pack API that added them. A rule on a `path` or `host` alone is
  for the sandbox, not a shell command, so it takes no samples: name it in the report as untested.

```toml
[[guard.deny]]
match = "acme-deploy prod"
reason = "production deploys go through the release pipeline"
samples = ["acme-deploy prod", "acme-deploy --wait prod"]
near_misses = ["acme-deploy staging", "acme-deploy-docs prod"]
```

- Samples check the pattern, not `[scope]`: a scope that misses the team's clones (another owner,
  an `https://` remote that SSH clones don't match, no `/*`) still validates, and every rule is
  silently off. So when the pack has `[scope]` or a rule-level `scope`, add `tests/test_guard.py`:
  each `match` and `tool` rule's first sample, through core's hook, in one repository the plan puts in scope,
  cloned over SSH and HTTPS. A rule-level scope needs a repository that scope matches.

```python
import os, shutil, tempfile, unittest
from pathlib import Path
from unittest import mock

from brainrc import config, guard
from brainrc.sources import load_pack
from brainrc.testing import bash, run_hook

PACK = Path(__file__).resolve().parent.parent
HOOK = config.REPO / "overrides" / "claude" / "hooks" / "guard_outward.py"
REMOTES = ["git@<host>:<owner>/<repo>.git", "https://<host>/<owner>/<repo>.git"]  # from the plan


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
```

## 6. Connector, scope and gates
`new pack` wrote `[extensions.gatework.ticket]` from `--ticket`; add `instructions` if the plan
has any. Add each gate as a line of `deliver_checks` under `[extensions.gatework]`.

## 7. Validate until clean
```bash
brainrc validate --pack '<folder>'
```
Repeat until it exits 0 and prints no `WARN` and no `ERROR`. Fix the pack, never the check: don't
delete a test, a tripwire, a fact, or a table the plan approved to make it pass. If the same error
survives three fixes, stop and show it.

One warning is expected when the plan says Gatework is off:
``no enabled pack reads [extensions] `gatework` `` (the connector, domain rows and gates, which
only Gatework reads). Keep those tables and name the warning in the report. Any other warning
still needs a fix.

## 8. Report
What was written (files, always-loaded tokens), the facts still to verify and by whom, and how to
enable it, which they do themselves:

```toml
# packs.local.toml
[<name>]
path = "<folder>"
```

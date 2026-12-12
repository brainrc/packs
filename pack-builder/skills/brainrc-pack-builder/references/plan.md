# The pack plan

Copy the template, fill every section, and write `Not applicable:` and the reason where a section
has nothing. Mark a value you inferred from the files `(inferred)` until they confirm it. The
rules each section must meet follow the template.

```markdown
# Pack plan: <name>
Status: proposed, not approved
Approving writes the pack into <folder> with `brainrc new pack`, `import`, `new rule`, `new skill`,
`audit-facts --list` and `validate --pack` (which runs the pack's tests), and changes nothing else.

## Identity
- Name: <name> · Prefix: <prefix>- · ID: <owner>/<name> · Folder: <where it will be written>
- Description: <one line>
- Audience and visibility: <team | employer | stack | personal>, <private | public>
- Edited with: <claude, gemini, ...>
- Gatework: <on | off | on, not fetched yet>
- Naming check: `brainrc new pack '<name>' --to '<folder>' --id '<owner>/<name>' --prefix '<prefix>-' --description '<description>' --harness '<tools>' --ticket '<github|jira|local|none>' [--refs '<REF-*>'] [--host '<jira site>'] --yes --dry-run` → <no errors | the errors>

## Sources
| File | Becomes | Stays where it is |
|---|---|---|

## Rules (every session)
| Rule | Why it applies wherever the pack does |
|---|---|

## Domain rows
| Files | Skill | Offline checks | From |
|---|---|---|---|

## Facts topics
| Topic | Reference | Owner | Checked against | Audit claim |
|---|---|---|---|---|

## Tripwires
| ID | Pattern | Message | Old value it stops |
|---|---|---|---|

## Guard rules
| Deny or ask | Match, tool, path or host | Reason | Scope |
|---|---|---|---|

## Connector
<ticket system, connector skill, refs, host> or Not applicable: <why>

## Scope
<remotes, paths, kube_contexts, aws_profiles, tickets> or Not applicable: applies everywhere, because <why>

## Gates
<deliver checks, one per line> or Not applicable: <why>

## Context cost
<rules + descriptions, estimated tokens> against max_always_tokens <budget>

## Open questions
<none, or each one>
```

## What each section must meet

- **Identity.** brainrc's [naming rules](https://github.com/brainrc/brainrc/blob/main/docs/packs.md#naming):
  `brainrc-` and `brainrc/` are reserved; a published prefix starts with the owner's handle; no
  vendor names (`aws`, `github`, `openai` and the like); nothing one or two edits from an official
  name; lowercase letters, digits and hyphens; a prefix of 2 to 24 characters. The `--dry-run`
  command checks all of them and writes nothing; paste its errors, or "no errors". Give it the
  description, `--harness` (the tools under Edited with) and the Connector's `--ticket`, with
  `--refs` and `--host` for Jira: with `--yes`, anything left out falls back to every enabled
  harness and no tickets, and the same command, without `--dry-run`, is the one that starts the
  pack. The command runs before approval, so nothing in it may run anything: every value goes
  in single quotes, and none holds `'`, `"`, `$`, `` ` `` or `\`. Write the description in your
  own words, never copied from their files ("the storefront team pack", not "the team's pack").
  The folder must be new or empty, because `brainrc new pack` won't write into one with files.
  Gatework reads the Connector, Domain rows and Gates. While it's on but not fetched yet,
  `validate` can't check those, so the plan isn't ready: ask them to run `brainrc apply`
  themselves, then read its state again. With it off, keep those sections if they want them for
  later, and say that `validate` will warn that no enabled pack reads them.
- **Sources.** Every instruction file you read gets a row: imported as rules (`brainrc import`;
  Cursor, Copilot and Windsurf rules scoped by globs become skills with a domain row), used only
  for the plan, or left out, with why.
- **Rules.** Rules load in every session, so keep only what applies everywhere the pack does;
  anything about one kind of file is a domain skill instead.
- **Domain rows.** One row per stack the pack writes a skill for, with globs and the offline
  commands its Validate section will list. A stack an official pack covers is a row of `enable
  brainrc/<pack>`, not a new skill.
- **Facts topics.** One reference per topic (repositories, hosts, tools, teams, or theirs), each
  with an owner who checks it and the source it's checked against. In the pack each reference
  carries `verified:` (the day it was last checked) and `owner:`
  ([facts](https://github.com/brainrc/brainrc/blob/main/docs/packs.md#facts)). A fact a read-only
  lookup can confirm (a repository with `gh api`, a host with `host`) gets an audit claim
  ([auditing facts](https://github.com/brainrc/brainrc/blob/main/docs/packs.md#auditing-facts)).
- **Tripwires.** One per fact that changed, so the old value can't come back, plus the
  home-folder tripwire `brainrc new pack` writes. Give a pattern that matches the old value and
  not the new one.
- **Guard rules.** `[[guard.deny]]` refuses and `[[guard.ask]]` asks first
  ([guard rules](https://github.com/brainrc/brainrc/blob/main/docs/packs.md#guard-rules)). A
  `match` is a command's program and words, a `tool` an MCP tool's name, and a `path` or `host`
  a file or domain for the sandbox. Each rule names the near miss it must let through.
- **Connector.** At most one ticket system per pack: `github`, `jira` (with its site) or `local`.
- **Scope.** Without one, the pack's guard rules and gates apply in every repository, personal
  ones included; an employer or team pack nearly always needs one.
- **Gates.** What a change must meet beyond CI, as `deliver_checks` that Gatework lists at its
  Deliver gate as done, not applicable or not run. A check CI already runs isn't a gate.
- **Context cost.** Count about 4 characters per token for the rules and descriptions. Over
  `max_always_tokens`, move detail out of rules and into skills.

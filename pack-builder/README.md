# brainrc/pack-builder

Build a brainrc pack of your own from what you already have: it reads your `CLAUDE.md`,
`AGENTS.md`, Cursor, Copilot and Windsurf rules and your repository's layout, asks what they
don't say (stack, ticket system, gates, risky commands), and writes a pack plan for you to
approve before any file is written. Once you approve it, it generates the pack with brainrc's own
commands and checks it until `brainrc validate --pack` passes with no warnings.

An official [brainrc](https://github.com/brainrc/brainrc) pack: one folder of
[brainrc/packs](https://github.com/brainrc/packs). brainrc installs its skills into every
AI coding tool it manages. It is not a default pack: nothing changes until you enable it.

## Use it

Add it to brainrc's `packs.local.toml`, then run `brainrc apply`. Installing from a folder
of a repo (`subdir`) needs a brainrc release that includes
[#121](https://github.com/brainrc/brainrc/issues/121) (0.8.32 or later). This pack needs pack API
1.2 (`requires_api = "^1.2"`) and a brainrc release that lists `brainrc/pack-builder` as an
official pack: the first release after 0.8.49.

```toml
# packs.local.toml
[pack-builder]
git = "https://github.com/brainrc/packs.git"
ref = "<a tag of brainrc/packs>"
subdir = "pack-builder"
```

Then ask your agent to build a pack, for example "turn our CLAUDE.md into a brainrc pack for the
team". It works beside Gatework, brainrc's default pack: none of its skills share a name with
Gatework's.

## What's in it

| Skill | What it's for |
|---|---|
| [`brainrc-pack-builder`](skills/brainrc-pack-builder/SKILL.md) | Build a brainrc pack for a team, an employer, a stack or yourself from the instruction files you already have and a short interview, with a pack plan to approve first. Use when asked to create, generate or set up a brainrc pack, or to turn CLAUDE.md, AGENTS.md or Cursor rules into one. |

The plan covers the pack's name and prefix (checked against brainrc's
[naming rules](https://github.com/brainrc/brainrc/blob/main/docs/packs.md#naming)), the files it
imports, its rules, domain rows, dated [facts](https://github.com/brainrc/brainrc/blob/main/docs/packs.md#facts)
topics, tripwires, [guard rules](https://github.com/brainrc/brainrc/blob/main/docs/packs.md#guard-rules),
ticket connector, scope and gates. Every section is filled or marked not applicable, and the skill
stops for your approval before it writes a file.

From the approved plan it runs `brainrc new pack`, `brainrc import`, `brainrc new skill` and
`brainrc new rule`, writes the dated facts, tripwires and guard rules with a test for each rule,
and validates. It writes only inside the new pack's folder: you enable the pack yourself.

## Cost and permissions

Every session loads about 72 tokens from this pack: its rules and skill descriptions
(`brainrc tokens` shows the same count). A skill's body loads only when it's used.

It adds no hooks, MCP servers, tool grants or network domains
([permissions.toml](permissions.toml)).

## Evals

[evals/triggers.toml](evals/triggers.toml) has 2 requests: each skill gets one that
should load it and a near miss that shouldn't. brainrc merges them into
`python3 scripts/evals.py triggers` when the pack is enabled. That check needs a model, and
nothing here calls one in CI, so the delta with and without this pack is **unmeasured**.

[evals/cases/pack-builder-001.toml](evals/cases/pack-builder-001.toml) says what a run of the skill
should build: given a sample `CLAUDE.md` and scripted answers
([evals/runs/pack-builder-001/input](evals/runs/pack-builder-001/input)), the pack must validate with
no warnings beside Gatework and have a domain row, a dated facts skill and its tripwires. CI grades
a recording, not a live run of the skill: on 2026-12-01 a build session followed the skill's
references by hand on that input to write `plan.md` and `acme-web/`, and on 2026-12-12 parts of
both were edited by hand to match later template changes and the plan. `tests/test_eval.py` grades
that recording with brainrc's `evals.py check` on every CI run, with no model, and skips when the
default packs can't be fetched. So CI checks that the recorded pack still validates; a change to the
skill's references can still break what it builds without CI noticing. To grade a live run, run the
skill on the same input and point `check` at its folder.

## Sources

The plan follows brainrc's own pack reference
([docs/packs.md](https://github.com/brainrc/brainrc/blob/main/docs/packs.md)) and reads only the
files brainrc's importers read ([import](https://github.com/brainrc/brainrc/blob/main/docs/packs/import.md)).

Issues: [#122](https://github.com/brainrc/brainrc/issues/122): the plan
[#168](https://github.com/brainrc/brainrc/issues/168), generating the pack
[#169](https://github.com/brainrc/brainrc/issues/169), the eval case
[#170](https://github.com/brainrc/brainrc/issues/170).

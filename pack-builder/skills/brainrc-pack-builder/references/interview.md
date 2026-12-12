# Read, then interview

## Read

In each folder they name (a repository, or their home configuration), read only. Note for each
file what it holds: rules, conventions, commands, risky commands, hosts, names, ticket refs.

**Instruction files** brainrc's importers read (`brainrc import` takes these, and nothing else):

| Tool | Files |
|---|---|
| Claude Code, and any tool that reads `AGENTS.md` | `CLAUDE.md`, `AGENTS.md`, and `CLAUDE.local.md` only if they name it (it's personal) |
| Cursor | `.cursor/rules/**/*.mdc`, `.cursorrules` |
| Copilot | `.github/copilot-instructions.md`, `.github/instructions/**/*.instructions.md` |
| Windsurf | `.windsurfrules`, `global_rules.md`, `.windsurf/rules/**/*.md` |
| A Claude Code plugin | a folder with `.claude-plugin/plugin.json` |

A `CLAUDE.md` line that is only `@path` pulls in that file. Read it when it is inside a folder
they named; ask before reading any other (`~/...`, or outside those folders): it may be personal,
and the pack may be public. If they say no, the plan doesn't import that `CLAUDE.md` with `brainrc
import`, which follows its imports too: it lists the lines to copy into rules by hand. Other
tools' files can inform the plan, but the pack can't import them.

**The repository's shape**:
- Top-level folders and build files (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`,
  `*.tf`, `Chart.yaml`, `Dockerfile`, `Makefile`): the stack, and the file globs for domain rows.
- CI files (`.github/workflows/`, `.gitlab-ci.yml`) and `CODEOWNERS`: the gates and the owners.
- `git remote -v`: the remotes, for the pack's scope.
- `brainrc.toml` and `packs.local.toml`, if there are any: the packs already enabled, so the new
  pack doesn't repeat one.
- Gatework's state, for the plan's Identity: `off` when `packs.local.toml` sets `enabled = false`
  under `[gatework]`; otherwise it's on, and `brainrc status`, which writes nothing, prints a
  `FETCH` line for `gatework` while it isn't fetched yet (or is due an update): record that as
  `on, not fetched yet`.

Read no file that holds secrets (`.env`, credentials, keys), even when an instruction file points
at it: the plan names such files, it never quotes them.

## Questions

Ask only what the files left open, one question at a time, and put your guess in the question so
they can answer "yes". Each answer fills a section of the plan ([plan.md](plan.md)).

1. **Who is it for, and where will it live?** A team, an employer, a stack or one person; a
   private repository or a public one. A public pack carries no employer or client names and no
   internal hosts. → Identity
2. **Who publishes it?** The GitHub user or organization that owns it, for the ID
   `<owner>/<pack>` and the prefix. → Identity
3. **Which stacks, and which files are they?** Languages, frameworks, infrastructure, each with
   its file globs and the commands that check it offline (lint, format, type check, test).
   Where an official pack covers a stack (`brainrc/python`, `brainrc/node-ts`, `brainrc/rust`,
   `brainrc/go`, `brainrc/terraform-aws`, `brainrc/kubernetes`), suggest enabling it rather than
   writing the same skill again. → Domain rows
4. **Which ticket system?** GitHub issues, Jira (and its site), local files, or none, and the
   ticket refs (`ACME-*`). → Connector
5. **What has to be true before a pull request?** Checks, reviews and sign-offs a change needs
   beyond CI. → Gates
6. **Which commands must an agent never run, and which only after asking?** Deploys, production
   databases, destructive scripts, cloud CLIs pointed at production; credential files and hosts
   an agent must not read or reach. → Guard rules
7. **What do agents get wrong from memory?** Repository names, hosts, service and team names,
   tools, and who owns each topic. Which facts changed recently, and what was the old value? →
   Facts topics, Tripwires
8. **Where does the pack apply?** Git remotes, folders, Kubernetes contexts, AWS profiles, ticket
   refs. A pack without a scope applies everywhere. → Scope
9. **Which tools will they edit the pack with?** Claude Code, Gemini and the rest, so the pack
   gets the files each one reads. → Identity
10. **Which parts of the files should stay where they are?** A rule that only fits one repository
    stays in that repository's `CLAUDE.md`; the pack carries what applies wherever it does. →
    Sources

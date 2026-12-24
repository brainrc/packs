# Changelog

brainrc/packs follows semver, one version for every pack in this repo: a tag of this repo is what
`ref` names in `packs.local.toml`. While it is `0.x`, a change that breaks a pack's users (a skill
or pack removed or renamed, a narrower `requires_core` or `requires_api`) bumps MINOR; new packs,
new skills, fixes and docs bump PATCH.

## 0.2.6 (2026-12-24)

- pack-builder: each `match` and `tool` guard rule it writes now carries `samples` and `near_misses` (pack API 1.4), which `validate` checks against core's guard; `tests/test_guard.py` shrinks to a scope check, kept for packs with a `[scope]`, that runs each command and MCP tool rule's first sample through core's hook in an in-scope clone over SSH and HTTPS, so a scope that misses the team's repositories fails; the recorded `acme-web` run has both and requires `^1.4` (#9).
- CI checks every pack against brainrc core v0.8.66, which has pack API 1.4, in place of v0.8.51.

## 0.2.5 (2026-12-16)

- The domain skills `brainrc-go-service`, `brainrc-db-migrations` (go), `brainrc-gitops`
  (kubernetes) and `brainrc-aws` (terraform-aws) now use the four headings core's validate checks
  for: Validate, Conventions, Review checklist and Never without approval. Their guidance is
  mostly the same, regrouped, with an approval list added where a skill had none and a review checklist for
  `brainrc-aws`.
- Some items in those skills are stricter than before: a backfill against a shared environment now
  needs approval like a migration, so does a breaking change to an exported Go API, AWS approval
  covers objects, messages and commands as well as resources, and an `"Action": "*"` / `"Resource": "*"` pair in an
  IAM policy is CRITICAL.

## 0.2.4 (2026-12-15)

- Every pack that pinned only `requires_core = ">=0.8, <0.9"` now pins the pack API with
  `requires_api = "^1"`, so core 0.9 and later still load it; `requires_core` stays only for cores
  0.8.39 and older, which don't read `requires_api`. `packs.py check` fails a pack with no
  `requires_api`.

## 0.2.3 (2026-12-12)

- pack-builder ships an eval case (brainrc/brainrc#170): given a sample `CLAUDE.md` and scripted
  answers, the pack the skill generates must validate with no warnings beside Gatework and have a
  domain row, dated facts and its tripwires. It ships a recording, not a live run: the skill's
  steps followed by hand on 2026-12-01 and edited by hand on 2026-12-12 for later template changes.
  `tests/test_eval.py` grades that recording with brainrc's `evals.py check`, with no model.

## 0.2.2 (2026-12-12)

- pack-builder generates the pack once its plan is approved: `brainrc new pack`, `import`, rules,
  domain skills, dated facts and claims, tripwires, guard rules with tests, then `validate --pack`
  until it passes with no warnings, writing only inside the new pack's folder. The plan records
  whether Gatework is on, and says what approving writes (#5).

## 0.2.1 (2026-12-02)

- Add the pack-builder pack, which interviews you and writes a pack plan (#4).
- Release on every merge to main, as brainrc and Gatework do: `changelog.d/` fragments set the next
  version, and `release.yml` validates every pack, folds the fragments into `CHANGELOG.md`, bumps
  `VERSION`, tags `v<VERSION>`, makes the GitHub Release and starts the signing run on the tag. A
  commit where a pack fails validation isn't tagged, and a merge with no fragment releases nothing.
  Running the workflow by hand from the Actions tab finishes a release that stopped partway.

## 0.2.0 (2026-11-30)

- Each pack is signed with Sigstore on a release tag (#2), and a release runs from the Actions tab:
  it tags main, then starts the signing run on that tag (#3).

## 0.1.0 (2026-11-26)

- The nine official packs (#1).

# acme-web

The Acme storefront team pack: chart checks, dated facts and deploy guard rules

A [brainrc](https://github.com/brainrc/brainrc) pack: brainrc installs its rules and skills into
every AI coding tool it manages, next to its own.

## Use it

On one machine, add it to brainrc's `packs.local.toml` and apply:

```toml
[acme-web]
git = "<this repository's URL>"
ref = "<a tag>"
```

For every agent in one repository, add it to that repository's `brainrc.toml` instead, as
`[packs.acme-web]` with the same keys.

Enable the official packs for the storefront's other stacks beside it:
[`brainrc/node-ts`](https://github.com/brainrc/packs/tree/main/node-ts) for `web/` and
[`brainrc/go`](https://github.com/brainrc/packs/tree/main/go) for `api/`.

## What's in it

| Path | What |
|---|---|
| `pack.toml` | the pack's name, its `acme-` prefix and the brainrc versions it works with |
| `rules/` | rules every session loads; keep them short |
| `skills/acme-facts/` | facts about acme-web that agents load when they need one |
| `skills/acme-charts/` | the Helm charts in `deploy/`: offline checks, conventions, review checklist |
| `tripwires.toml` | stale facts that must not come back |
| `tests/` | the pack's own tests, its guard rules among them |

## Change it

Read [AGENTS.md](AGENTS.md) first. Then check the pack the way its CI does:

```bash
brainrc validate --pack .
```

# brainrc packs

The official packs for [brainrc](https://github.com/brainrc/brainrc), one per folder. Gatework,
brainrc's default pack, has [a repo of its own](https://github.com/brainrc/gatework).

| Folder | ID | What | Tokens every session | With Gatework |
|---|---|---|---|---|
| [`starter`](starter/) | `brainrc/starter` | a small base for a setup without Gatework: find a project's commands | 58 | off |
| [`review`](review/) | `brainrc/review` | review, PR description, commit message and unslop | 148 | off |
| [`go`](go/) | `brainrc/go` | Go services and database migrations | 119 | exclude its copies |
| [`terraform-aws`](terraform-aws/) | `brainrc/terraform-aws` | Terraform and AWS | 103 | exclude its copies |
| [`kubernetes`](kubernetes/) | `brainrc/kubernetes` | Kubernetes, GitOps and containers | 198 | exclude its copies |
| [`python`](python/) | `brainrc/python` | Python: Ruff and pytest | 60 | on |
| [`node-ts`](node-ts/) | `brainrc/node-ts` | Node and TypeScript: tsc and ESLint | 62 | on |
| [`rust`](rust/) | `brainrc/rust` | Rust: rustfmt, Clippy and cargo test | 50 | on |
| [`security-baseline`](security-baseline/) | `brainrc/security-baseline` | guard rules for credential files, secret protection and a sandbox profile | 0 | on |
| [`pack-builder`](pack-builder/) | `brainrc/pack-builder` | build a pack of your own from your instruction files and an interview | 72 | on |
| [`pstack`](pstack/) | `brainrc/pstack` | pstack agent workflows, principles, and verification skills | 3305 | on |

"Tokens every session" is what the pack's skill descriptions and rules add to every session; a
skill's body loads only when it's used. "With Gatework" says how the pack sits beside Gatework:
`on` works alongside it, `exclude its copies` takes over skills Gatework 0.8 still ships (the
pack's README lists the `exclude` lines), and `off` is for a setup with Gatework turned off.

## Use one

Add it to brainrc's `packs.local.toml` with the folder as `subdir`, then run `brainrc apply`:

```toml
[python]
git = "https://github.com/brainrc/packs.git"
ref = "<a tag of this repo>"
subdir = "python"
```

`subdir` needs a brainrc release that includes
[brainrc/brainrc#121](https://github.com/brainrc/brainrc/issues/121) (0.8.32 or later). For
every agent in one repository, put the same keys under `[packs.python]` in its `brainrc.toml`.
brainrc's lock records the folder and commit, so `brainrc install --frozen` gives every machine
the same files.

## Each pack ships

- `pack.toml`: its ID, prefix (`brainrc-`), the brainrc versions it works with and a token budget.
- `skills/`: Validate / Conventions / Review checklist / Never without approval.
- `evals/triggers.toml`: a request that should load each skill and a near miss that shouldn't,
  merged into `scripts/evals.py triggers` when the pack is enabled. That check needs a model, and
  nothing here calls one, so each pack's delta is unmeasured until someone runs it.
- `permissions.toml`: the hooks, MCP servers, tool grants and network domains it adds, as
  `brainrc.lock` records them.
- `tests/`: run by `brainrc validate --pack <folder>`; they keep the README's token cost and the
  permission manifest true.

CI runs brainrc's `validate-pack` action on every folder.

## Releases

Every merge to `main` that carries a [`changelog.d/`](changelog.d/) fragment releases, as brainrc
and Gatework do: [`release.yml`](.github/workflows/release.yml) folds the fragments into
[`CHANGELOG.md`](CHANGELOG.md), bumps `VERSION` by the largest `bump`, tags `v<VERSION>`, makes
the GitHub Release and starts the signing run on that tag. It calls
[`validate.yml`](.github/workflows/validate.yml) first, so a commit where any pack fails isn't
tagged or signed. A merge with no fragment releases nothing. If a run fails partway, including its
signing run, **Actions > release > Run workflow** on `main` finishes it; every step skips what's
already done. If `main` is protected, let GitHub Actions push to it, or the release commit and tag
can't land. Pushing a `v*` tag yourself signs it too.

## Signatures

Each release tag (`v*`) runs [`.github/workflows/sign.yml`](.github/workflows/sign.yml), which
signs every pack keyless with [Sigstore](https://docs.sigstore.dev/quickstart/quickstart-ci/) from
GitHub Actions OIDC: no keys or secrets. It signs the statement brainrc's `brainrc add` rebuilds
(the pack's name, the tag's commit and the pack folder's git tree) and uploads one
`<folder>.sigstore.json` bundle per pack as the run's artifact; the pack index records them. `add`
checks each one with `cosign verify-blob` against
`https://github.com/brainrc/packs/.github/workflows/sign.yml@refs/tags/<tag>` and the issuer
`https://token.actions.githubusercontent.com`
([tiers and signatures](https://github.com/brainrc/brainrc/blob/main/docs/packs/pack-index.md#tiers-and-signatures)).
A pack's folder name must equal its `pack.toml` `name`, or the run fails.
Signing doesn't wait for CI, so tag a commit whose checks passed. The artifact expires with the
repo's artifact retention (90 days by default), so copy the bundles into the index before then.

## License

MIT, as brainrc.

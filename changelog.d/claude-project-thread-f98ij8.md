---
bump: patch
---
- Add the pack-builder pack, which interviews you and writes a pack plan (#4).
- Release on every merge to main, as brainrc and Gatework do: `changelog.d/` fragments set the next
  version, `release.yml` folds them into `CHANGELOG.md`, bumps `VERSION`, tags `v<VERSION>`, makes
  the GitHub Release and starts the signing run on the tag. A merge with no fragment releases
  nothing. Running the workflow by hand from the Actions tab does the same, as a fallback.

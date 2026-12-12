---
bump: patch
---
- pack-builder ships an eval case (brainrc/brainrc#170): given a sample `CLAUDE.md` and scripted
  answers, the pack the skill generates must validate with no warnings beside Gatework and have a
  domain row, dated facts and its tripwires. It ships a recording, not a live run: the skill's
  steps followed by hand on 2026-12-01 and edited by hand on 2026-12-12 for later template changes.
  `tests/test_eval.py` grades that recording with brainrc's `evals.py check`, with no model.

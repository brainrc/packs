---
bump: patch
---
- pack-builder ships an eval case (brainrc/brainrc#170): given a sample `CLAUDE.md` and scripted
  answers, the pack the skill generates must validate with no warnings beside Gatework and have a
  domain row, dated facts and its tripwires. The run recorded on 2026-12-01 ships with it, and
  `tests/test_eval.py` grades that recording with brainrc's `evals.py check`, with no model.

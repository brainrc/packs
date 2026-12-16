---
bump: patch
---
- pack-builder: each `match` and `tool` guard rule it writes now carries `samples` and `near_misses` (pack API 1.4), which `validate` checks against core's guard, in place of a `tests/test_guard.py`; the recorded `acme-web` run has them and requires `^1.4` (#9).
- CI checks every pack against brainrc core v0.8.66, which has pack API 1.4, in place of v0.8.51.

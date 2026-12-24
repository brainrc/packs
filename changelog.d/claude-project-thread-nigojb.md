---
bump: patch
---
- pack-builder: each `match` and `tool` guard rule it writes now carries `samples` and `near_misses` (pack API 1.4), which `validate` checks against core's guard; `tests/test_guard.py` shrinks to a scope check, kept for packs with a `[scope]`, that runs each command and MCP tool rule's first sample through core's hook in an in-scope clone over SSH and HTTPS, so a scope that misses the team's repositories fails; the recorded `acme-web` run has both and requires `^1.4` (#9).
- CI checks every pack against brainrc core v0.8.66, which has pack API 1.4, in place of v0.8.51.

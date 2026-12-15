---
bump: patch
---
- Every pack that pinned only `requires_core = ">=0.8, <0.9"` now pins the pack API with
  `requires_api = "^1"`, so core 0.9 and later still load it; `requires_core` stays only for cores
  0.8.39 and older, which don't read `requires_api`. `packs.py check` fails a pack with no
  `requires_api`.

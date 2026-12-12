---
bump: patch
---
- pack-builder generates the pack once its plan is approved: `brainrc new pack`, `import`, rules,
  domain skills, dated facts and claims, tripwires, guard rules with tests, then `validate --pack`
  until it passes with no warnings, writing only inside the new pack's folder. The plan records
  whether Gatework is on, and says what approving writes (#5).

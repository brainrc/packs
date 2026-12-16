---
bump: patch
---
- The domain skills `brainrc-go-service`, `brainrc-db-migrations` (go), `brainrc-gitops`
  (kubernetes) and `brainrc-aws` (terraform-aws) now use the four headings core's validate checks
  for: Validate, Conventions, Review checklist and Never without approval. Their guidance is the
  same, regrouped, with an approval list added where a skill had none and a review checklist for
  `brainrc-aws`.
- Some items in those skills are stricter than before: a backfill against a shared environment now
  needs approval like a migration, so does a breaking change to an exported Go API, AWS changes go
  through IaC where they can with no "normally", and an `"Action": "*"` / `"Resource": "*"` pair in an
  IAM policy is CRITICAL.

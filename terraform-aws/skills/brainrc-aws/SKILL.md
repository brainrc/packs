---
name: brainrc-aws
description: AWS account safety, CLI usage, and review checklists for IAM, networking, S3, KMS, EKS, and cost. Use when a change or task involves AWS resources, IAM policies, the aws CLI, or AWS-specific Terraform.
---

# aws

## Validate
AWS changes go through IaC: validate them offline with the `brainrc-terraform` skill's commands.
A policy document outside Terraform must at least parse: `python3 -m json.tool policy.json >/dev/null`.

## Conventions
### Account safety
- Never rely on the default profile. Every command names `--profile <p>` (or runs with an
  `AWS_PROFILE` the user confirmed) and `--region`.
- Before the first AWS call in a work item, run `aws sts get-caller-identity --profile <p>` and
  show the account ID and role to the user. Record it in `state.targets.aws`.
- Read-only calls (`describe-*`, `list-*`, `get-*`) are fine against the approved account.
- Never print or copy credentials, session tokens, or `~/.aws/credentials`. SSO login is the user's job.

### IAM
- No `"Action": "*"` / `"Resource": "*"` pairs; scope `Resource` to ARNs; use `Condition` keys
  (`aws:SourceArn`, `aws:PrincipalOrgID`, `aws:RequestedRegion`) for cross-service and cross-account access.
- `iam:PassRole` restricted to specific role ARNs. Watch for `iam:*`, `sts:AssumeRole` on `*`,
  and `kms:*`: CRITICAL unless justified.
- Trust policies: specific principals; OIDC trust (GitHub Actions, EKS IRSA/Pod Identity)
  pinned to `sub` claims (repo/branch, namespace/service account).
- Prefer managed identities (IRSA / Pod Identity / instance profiles) over access keys.

### Networking
- Security groups: no `0.0.0.0/0` or `::/0` ingress except public load balancers on 80/443;
  reference SGs instead of CIDRs inside the VPC.
- Public subnets only for LBs/NAT; databases and workloads private. VPC endpoints for S3/ECR/STS
  where egress cost or isolation matters.

### Data
- S3: Block Public Access on, bucket policy denies non-TLS (`aws:SecureTransport`), SSE-KMS or
  SSE-S3, versioning for anything important, lifecycle rules for logs.
- RDS/DynamoDB: encryption, deletion protection, backups/PITR, not publicly accessible.
- KMS: key policies least-privilege, rotation enabled, `prevent_destroy` on keys.

### Cost callouts (mention in plan.md)
NAT gateways, cross-AZ traffic, provisioned IOPS, large instance classes, always-on
EKS node groups, CloudWatch log retention "never expire", data transfer to the internet.

## Review checklist
- IAM: a `"Action": "*"` / `"Resource": "*"` pair, unscoped `iam:PassRole`, `iam:*`, `sts:AssumeRole`
  on `*` or `kms:*` without a stated reason → CRITICAL; trust policies not pinned to specific principals.
- Networking: `0.0.0.0/0` or `::/0` ingress beyond public load balancers on 80/443; workloads in public subnets.
- Data: S3 without Block Public Access or TLS-only policy; RDS/DynamoDB without encryption,
  deletion protection or backups; KMS keys without rotation or `prevent_destroy`.
- Cost items above not called out in the plan.

## Never without approval
Anything that creates, modifies, deletes, invokes, starts, or stops something in an AWS account
(resources, objects, messages, commands); do it through IaC where it can be.

---
verified: 2026-12-01
owner: acme-platform-team
---

# Hosts and environments

One line each, checked against DNS; never a secret.

- `orders-db.acme.example`: the production orders database. Agents don't connect to it; use the
  staging copy.

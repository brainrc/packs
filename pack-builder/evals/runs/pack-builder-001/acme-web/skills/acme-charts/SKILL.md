---
name: acme-charts
description: "Acme's Helm charts in deploy/: lint and render them offline, conventions and a review checklist. Use when changing deploy/charts or any YAML under deploy/."
---

# acme-charts

For `deploy/**/*.yaml`, `deploy/charts/*`.

## Validate (offline)

```bash
helm lint deploy/charts/*        # every chart, before any change to deploy/
helm template deploy/charts/<chart>   # renders without a cluster; read the diff it makes
```

## Conventions

- The charts deploy both the web app (`web/`) and the API (`api/`); a change to one chart's values
  can change the other's, so render both.

## Review checklist

- [ ] `helm lint` passes on every chart the change touches.
- [ ] The rendered manifests changed only where the change meant them to.

## Never without approval

- Deploy: `acme-deploy staging` is fine when asked; `acme-deploy prod` never, since production
  deploys go through the release pipeline.

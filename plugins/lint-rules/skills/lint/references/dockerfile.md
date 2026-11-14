---
paths:
  - "**/.pre-commit-config.yaml"
  - "**/.hadolint.yaml"
  - "**/.hadolint.yml"
---

# Dockerfiles

Signal: a `Dockerfile`.

```yaml
      - id: hadolint
        name: hadolint
        entry: hadolint
        language: system
        types: [dockerfile]
```

By name, **not** the container-image variant: that one needs a running
container daemon in whatever session is committing, which is a dependency on
the developer's machine state rather than on the repository.

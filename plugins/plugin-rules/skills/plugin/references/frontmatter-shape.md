---
paths:
  - "**/skills/*/references/*.md"
---

# One written shape for frontmatter

Binds conventions plugins only — plugins whose skills carry rules for an
agent to follow; a plugin whose skills operate a tool is not held to it.

Frontmatter is read two ways: by a YAML parser, and by a reader that scans
lines. The two see the same block only when it has one shape; in any other,
a file can be scoped to one reader and unscoped to the other. A rule file
whose first line is `---`:

- **Opens its frontmatter with a line that is exactly `---`**, and **closes
  it with a line that is exactly `---`** — no trailing whitespace, no
  carriage return.
- **Starts `paths:` at the beginning of its line**, never indented.

A file whose first line is not `---` is not held to this. Check it before
commit; hold it with a test where the repository has one, failing with the
file named.

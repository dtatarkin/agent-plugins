---
name: metabase
description: Rules for working with Metabase — query authoring (MBQL vs native SQL), where entities land in collections, and the Terraform root that holds Metabase content. Load whenever creating or updating anything in Metabase — questions, dashboards, models, collections — by any mechanism, and when writing or changing a Terraform root that declares Metabase content.
---

# Metabase rules

This skill is a **router**. It holds no rules itself — the canonical rules live
in this skill's `references/` directory. Read **only** the topic file(s) relevant
to the change, then follow them.

| You are… | Read |
|----------|------|
| Authoring or editing a question or model query (MBQL vs native SQL) | `references/query-language.md` |
| Creating any entity — choosing which collection it lands in | `references/collections.md` |
| Writing or changing the Terraform root that holds Metabase content — provider, importer, credentials, apply order | `references/terraform-root.md` |

If a change spans several topics, read each relevant file. Do not guess at the
rules — read the file.

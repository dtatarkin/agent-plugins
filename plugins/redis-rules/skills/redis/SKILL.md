---
name: redis
description: Redis usage patterns — distributed locking (redis-py Lock: TTL, release, eviction, worker-task contention) and hierarchical, enum-backed key naming. Load when writing Redis lock or coordination code, or naming Redis keys.
---

# Redis rules

This skill is a **router**. It holds no rules itself — the canonical rules live
in this skill's `references/` directory. Read **only** the topic file(s) relevant
to the change, then follow them.

| You are editing… | Read |
|------------------|------|
| Distributed locks / coordination (acquire, release, TTL, lock instance, worker contention) | `references/distributed-locking.md` |
| Redis key names — lock or cache keys, their prefixes and builders | `references/keys.md` |

If a change spans several topics, read each relevant file. Do not guess at the
rules — read the file.

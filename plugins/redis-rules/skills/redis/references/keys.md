# Redis key naming — recommendations

Recommendations for naming Redis keys — lock keys and the cache keys of the
same resources. Prefer these defaults; deviate when a situation genuinely
warrants it.

1. Name keys hierarchically as `"domain:resource:id"`, colon-separated from the
   broadest segment to the narrowest. Keys that share a prefix then group
   together for `SCAN … MATCH domain:resource:*`, and a key read alone says
   what it guards or caches.
2. Build key prefixes from `StrEnum` members, never from string literals
   scattered across call sites. A mistyped literal is silently a different
   key, and two modules that pick the same literal collide without either
   knowing; an enum member is checked where it is used and found by a search.
   Use two levels: a **shared root enum** with one member per domain
   (`billing = "billing:"`), and a **per-module leaf enum** whose members
   extend a root member (`invoice = f"{Root.billing}invoice:"`). The root is
   the single registry of domains, so two modules cannot claim the same one;
   each module owns its leaf.
3. Keep the function that builds a key (returning the `str`) apart from the one
   that builds the object using it (a lock, a cache entry), e.g. a
   `build_invoice_key(invoice_id)` beside a `build_invoice_lock(invoice_id)`.
   The key then serves every related operation on that resource without each
   restating the naming scheme.

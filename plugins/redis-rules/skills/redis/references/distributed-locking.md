# Distributed locking with Redis — recommendations

Recommendations for coordinating exclusive access across processes and hosts with
Redis. Prefer these defaults; deviate when a situation genuinely warrants it.

1. Acquire distributed locks through redis-py's `Lock` — `Redis.lock(name, …)`,
   `redis.asyncio`'s equivalent in async code, or a cache framework's `.lock()`
   helper that returns one — never a hand-rolled `SET key val NX PX` plus `DEL`.
   The library embeds a per-holder UUID token in the lock value and releases via
   a check-and-delete Lua script, so it won't delete a lock that has since
   expired and been re-acquired by someone else. Don't reimplement that. The
   token is thread-local by default: a lock acquired in one thread cannot be
   released or extended from another, so pass `thread_local=False` when a lock
   crosses threads.
2. Pass a `timeout` to every lock, and a `blocking_timeout` to every blocking
   acquire. Both default to `None`: a lock without a timeout never expires, so a
   holder that crashes strands it until someone deletes the key by hand, and a
   blocking acquire without one waits forever.
3. Give locks their own connection pool, separate from data and API caches **and
   from any broker or task queue sharing the same Redis**, so a burst of bulk
   traffic cannot exhaust the connections lock calls need. A pool does not
   isolate the server: every logical DB shares one command thread, so where
   bulk traffic slows the server itself, put locks on their own instance.
   Whatever holds lock keys must never evict them — `maxmemory-policy` applies
   to the whole server, and every policy but `noeviction` can drop a key that
   carries a TTL, which a lock does. An evicted lock lets a second holder in
   while the first still works. A logical DB of their own keeps locks out of a
   cache's `FLUSHDB`; Redis Cluster offers only DB 0, so there it takes a key
   prefix or a separate instance.
4. Express every lock TTL, blocking-timeout and lock-derived delay as a
   `timedelta`, not bare int/float seconds. Convert with `.total_seconds()` only
   at the call that requires seconds — redis-py's `Lock` raises `TypeError` on a
   `timedelta` — so durations stay self-describing and composable
   (e.g. `request_timeout + margin`) everywhere else.
5. Size a lock's TTL to outlast the work it guards. When a lock protects a
   bounded operation (e.g. an external API call with a timeout), set
   `timeout = operation_timeout + margin` and comment why the TTL is that long.
   When the work has no bound, keep the TTL short and renew it while the work
   runs (`lock.extend(…)` or `lock.reacquire()` from a heartbeat), stopping when
   the work ends. A lock that expires mid-operation provides no mutual
   exclusion — a second holder enters while the first is still working.
6. Never exit a code path still holding a lock. Use the lock as a context manager
   (`with lock:`) for inline critical sections. Otherwise acquire first, and only
   when `acquire()` returned `True` enter a `try` whose `finally` calls
   `release()`: releasing a lock that was never acquired raises `LockError`. An
   exception between acquire and release must not strand the lock — it would
   block every other holder until the TTL expires.
7. Treat a lock lost before release as a defect, not noise. When the TTL lapsed
   mid-work, `release()` — and so `with lock:` on exit — raises
   `LockNotOwnedError`, and an exception raised on exit replaces any exception
   the block itself raised. Fix the TTL (rule 5) rather than silence the error;
   pass `raise_on_release_error=False` only where a duplicate run is harmless,
   and log the loss there.
8. Use a Redis lock to avoid duplicate work, not as the only guard of
   correctness. A failover to an asynchronous replica can lose a held lock, and
   a holder paused past its TTL (GC, swap, a stalled host) resumes believing it
   still holds it. Where two concurrent writers would corrupt data, back the
   lock with a check the store enforces — a fencing token compared on write, a
   unique constraint, or a conditional update.
9. Build lock keys from a hierarchical, enum-backed scheme, and keep the key
   builder apart from the lock builder; see `keys.md`. A lock key built ad hoc
   at a call site can collide with another module's key or silently miss its
   own.
10. In background/worker tasks, acquire non-blocking (`blocking=False`) and fall
    back rather than stalling a worker. The usual fallback is the task queue's
    retry with a delay derived from the lock's TTL (in Celery,
    `self.retry(countdown=lock_ttl.total_seconds())`). The TTL is the holder's
    worst case, so the retry never fires while a healthy holder still runs.
    Bound the retries, and decide what happens when they run out — the task
    fails, or is dropped as a duplicate. Factor acquire-or-fallback into one
    shared decorator that takes a zero-argument lock builder, the acquire
    options and a fallback (a value, or a callable that returns one), and bind
    each task's specifics once where the task is declared. The zero-argument
    builder means this fits **fixed-key** tasks (one lock per task). For a
    **per-entity** lock whose key comes from a runtime id, don't force it
    through the decorator — acquire inline via the context manager (rule 6),
    passing the id to the key builder.
11. After acquiring a blocking lock, re-check the condition that motivated the
    work. For create-if-missing or refresh-if-stale flows, a concurrent caller
    you waited behind may have already done it — so re-read state under the
    lock and return early if it's now satisfied. This collapses concurrent
    callers into a single external call instead of each redundantly hitting
    the upstream.
12. Don't rely on reentrant locking. redis-py's `Lock` is not reentrant:
    re-acquiring the same key from a holder that already owns it fails at once
    when non-blocking, and otherwise waits until the TTL lapses and then takes
    the lock — by which point the outer section has already lost its exclusion
    (rule 5). Don't nest acquisition of the same lock — refactor so the
    critical section acquires once, or split the key.

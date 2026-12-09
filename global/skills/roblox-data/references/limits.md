# DataStore and MemoryStore limits (verified against Roblox docs)

Check the source page before relying on a number: Roblox changes these.

| Item | Value | Source |
|---|---|---|
| Data store name, key, scope | 50 characters each | error-codes-and-limits |
| Value | 4,194,304 characters per key | error-codes-and-limits |
| Per-key throughput | read 25 MB/min, write 4 MB/min; rounded up to whole KB per request | error-codes-and-limits |
| Game-server request budget (default) | read, write, remove: 60 + numPlayers x 40 per minute; list: 5 + numPlayers x 2 | error-codes-and-limits |
| Experience-wide (shared with Open Cloud) | read 300 + CCU x 40; write 300 + CCU x 20; list 300 + CCU x 2; remove 300 + CCU x 40 per minute | error-codes-and-limits |
| Queue per request type | 30 requests; beyond that errors 301-306 (dropped) | error-codes-and-limits |
| Storage | 500 MB + 1 MB x lifetime users (compressed latest versions) | error-codes-and-limits |
| `GetAsync` cache | 4 s per data store instance; `DataStoreGetOptions.UseCache = false` bypasses | versioning-listing-and-caching |
| Studio access | published games only; Studio shares live keys | data-stores index |
| Studio Run mode | static limits, may be lower than live | error-codes-and-limits |
| Ordered data store | numbers only, no versions/metadata | data-stores-vs-memory-stores, data-stores index |
| Memory store TTL | default and max 45 days | memory-stores index |
| Memory store quota | 64 KB + 1.2 KB x users (game-level); sorted map/queue max 1,000,000 items and 100 MB | memory-stores index |
| `BindToClose` | 30 s, bound functions run in parallel | DataModel reference |

Base URL for every source: https://create.roblox.com/docs/cloud-services/ (data-stores/..., memory-stores).

Throttle response: space calls with `60 / desired-per-minute` seconds, spread recurring saves with a random initial offset and jitter, and shard hot read-only keys; do not use sharding for write throttling.

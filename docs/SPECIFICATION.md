# Limit Order Book — local v0.1 contract

BOOK_ROOT selects private state. Configure immutable symbol/currency/tick_size/lot_size. New orders declare unique retained order_id, owner, buy/sell side, positive integer price_ticks and quantity_lots. Only resting limit/GTC orders belong here. Reductions strictly decrease remaining lots while preserving arrival priority; cancellation removes remaining quantity. Reusing an order ID fails even after cancellation. Snapshot returns book-state-v1, individual orders and aggregated descending bids/ascending asks. Crossed books are representable; matching policy belongs in 41. Owner fields are supplied identities, not authenticated access control. Price-time capacity and integer tick/lot limits are explicit; no exchange/network service or concurrent distributed book is implemented.

## Common interface

`limit-order-book run --file request.json` returns component_id, contract=`local-analysis-v1`, input_sha256 and result. SDK: `platform_book.engine.analyze(request)`. Financial inputs are finite exact decimal strings/integers within the documented helper bounds, not bool/binary floats. External decimals are capped at 34 digits/18 exponent places; internal arithmetic uses a 60-digit context. Statistical/solver functions explicitly use binary64. Unknown fields, duplicate JSON keys, nonfinite constants and requests over 10 MiB fail. Invalid/unavailable CLI operations exit 2 with generic redacted errors; SDK errors raise. State failures are not silently converted into successful execution.


## Durable local state

Mutations have unique command id and optional expected_revision. A single SQLite transaction checks current state, runs a trusted deterministic transition and writes state plus command receipt together. Identical commands return their original response even after later state changes; conflicting ID reuse or stale CAS fails. This is historical idempotency, not a fresh authorization decision. Failed transitions/size checks roll back. Snapshots checksum the state; private roots/files and symlink checks enforce a local filesystem boundary, not remote authentication or encryption. State is capped at 1 MiB, commands at 64 KiB, responses at 128 KiB and retained receipts at 100,000; no automatic pruning is implemented. Owner/venue identities are operator assertions. Use new roots for incompatible configurations.

## Evidence and rights

[Primary design reference](https://nasdaqtrader.com/trader.aspx?id=tradingusequities) informs conventions or scope; it is not a claim of complete standard/venue compliance, current rules, data rights or empirical validity. No third-party corpus, personal account or vendor market dataset is redistributed. Source metadata, model assumptions, roles and benchmark/rule choices must be reviewed by the operator. Tests and the executable example define the bounded release contract.

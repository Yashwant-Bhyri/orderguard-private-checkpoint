# Independent frozen paper oracle (v1)
Frozen from the candidate's public interface before running the audit. No other tests imported or scored. Fixed synthetic price: one quantity unit costs 10,000 cents. Book A begins at 700 units, signed cap 1,000; B is empty. No external effects.

Packet P1: kill during ALLOW(90), and during an authorized CANCELED receipt reporting 52 filled on those 90. Each should be all-or-nothing:
- At entry to COMMIT, after the pair of writes executed, SIGKILL the writer; a fresh process must see neither change. On retry both effects are applied exactly once. Second retry is a replay/duplicate.
- After COMMIT before returning the operation to its caller, SIGKILL the writer; a fresh process must see both changes. Retry has no second effect.
- Pre-ALLOW A state: (position=700, reserved=0); no decision, reservation, receipt. Post-ALLOW: (700,90); one ALLOW decision + one nonterminal reservation of 90. Pre-receipt equals post-ALLOW. Post-receipt: (752,0), exactly one terminal reservation with cumulative=52 and one receipt. No change to B.
- Confirm SIGKILL exit code, marker emitted from intended boundary, transaction state and independent SQLite snapshots match; integrity_check=ok. No claim of power loss or mid-fsync durability.

Packet P2: exact equality 700+300=1,000 is allowed; one above denied, a lost delivery acknowledgment does not free capacity, a trusted receipt for an unknown order causes a book-scoped freeze, a fresh positive request on A holds while a much larger one on B succeeds. Freeze survives reopen. Known replay remains only historical, and identical receipt replay cannot reopen the book or create an additional receipt. Exercise at least one altered-result control to show our oracle fails; also run tests under normal SQLite rollback journal and WAL if both available.

# Purpose-bound logical fixture manifest

Additive synthetic-only companion to [the expected-side oracle](LOGICAL_FIXTURE_ORACLE.md), following [P1's source-only handback](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7636559026).
The unchanged oracle can serialize any logical cut as a RESOLVED packet. This does
not make it an observed read. The canonical manifest stores only expected pins
and the purpose of each entry:

| Cut | Healthy | Lag |
| --- | --- | --- |
| C1 | Initial history | Initial history |
| C2 | Historical completion | Historical completion |
| C3 | Expected content for later separately observed read | Retained publication/archive/frontier reference |
| C4 | Hypothetical negative | Expected writer prefix, not a current packet |

The pure compare-only entry needs a separately supplied manifest SHA, exact
fictional lane/scope/attempt and distinct modeled producer and witness. Healthy
matches only an exact C3 modeled read with correct packet and heads. Lag matches
only C3 retained archive/frontier and independently pinned pointer plus C4
writer prefix, typed PUBLICATION_LAG and null packet. No matching digest, even
for an authentic logical RESOLVED C4 packet, can replace the required observation
or become current proof. The result is an enum only.

The modeled observer and enrollment are inputs, not authenticated identities or
trusted times. The protected SQLite member contract is pinned, not exercised or
reopened. No live SQLite, Stock, filesystem, host custody, browser/foreign
test, approval, PREP or RUN. No changes to the existing vectors or hashes.

```sh
python3.12 -B -m unittest -v research.offline_operator_package_inventory.test_fixture_manifest
```

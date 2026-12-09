# Did the owner receive the exact report?

At the North Gallery desk's next check, the review deadline had passed while it was offline. Whether anyone did the review was unknown. A draft said exactly that; the desk's inbox receipt did not mean the owner was told. In a second, explicitly simulated branch the fictional owner channel accepted the exact original bytes for the correct recipient. This did not establish that the person read it or complete the review. A later registrar record merited a new addendum; the first draft remains byte-for-byte unchanged. The crate's arrival is still unknown.

## Operator read (standard Python, no install)
From this directory:
```sh
python3 -B report.py --as-of 2026-12-15T15:01:00Z
python3 -B report.py --as-of 2026-12-15T15:02:00Z --with-paper-receipt
python3 -B -m unittest -v test_report
shasum -a 256 -c MANIFEST.sha256
```
The first read has a desk acknowledgment but no owner-channel receipt. The second reproduces [observed.json](observed.json), including both exact dated texts. Only initial/v1 has a fictional accepted-channel receipt; the addendum has none. The control rejects a receipt for the identical report sent to South instead of North, and a receipt for another body sent to the right recipient. These are pure checks on an in-memory copy; no receipt was sent or edited.

**Interface:** `report.inspect(as_of,include_paper_channel=False)` → `og.paper.owner-draft-history/v1`. Each entry includes the exact UTF-8 body (including its final newline), SHA‑256, scope, expected recipient, occurrence, version, time written and source-observation pin. Channel acceptance requires that body hash, recipient, scope, occurrence, version and monotone known times all match the pinned **simulation**. Without it, display **no evidence the owner was told**; do not translate that to “seen.” No outside contact is attempted in either branch. Source-state cutoffs here are when the paper adapter produced each observation; the adapter does not backdate later evidence. It composes separately published C09 desk-ack and registrar-evidence branches into one explicitly staged timeline, not a claim those events occurred in a real system.

**Reuse and boundary:** [C09 observed.json](../c09_due_review_adapter/observed.json) supplies the actual existing paper due item, desk acknowledgment and later completion evidence. [C10 telling PRD](../../../docs/prd/digests/C10_telling.md) distinguishes a true report from one that asserts completion. [The existing `check_owner_message`](../../../python/orderguard_mcp/core.py) checks a pre-send statement against the trusted order book; its own contract says a clean result cannot certify chronology. It can write promises when `final=True`; neither path is a receipt. We did not call that tool, start the owner simulator or reuse its hidden materials. This local fixed-scope adapter neither parses arbitrary claims nor provides authenticated, durable message transport. Text hashes establish byte identity, not source identity or human attention. The pinned JSON receipt is fictional evidence for this fixture, not a real signature. No private labels, service, model, credentials, inbox, exchange or real owner channel were accessed.

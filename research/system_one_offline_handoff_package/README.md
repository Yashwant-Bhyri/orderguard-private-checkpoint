# Frozen offline System One handoff receipts

This is a **receipt package, not a runtime or a replay**. Its exact parent is the [independent composed review `b5d13b3a`](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/commit/b5d13b3a52f78b4233ff9dbf0c206af14af7f06f), which reviews composed author `0bf939d6` on callback review `7289165c`. The [reservation and scope correction](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7614474674) distinguish the three closed gates below. The [manifest](manifest.json) lists full Git IDs/parents, exact blob IDs and file SHA-256 pins for the stock readers, System One receiver, unchanged portable recipient, OpenCode callback sources, separate review fixtures and receipts. The independent composed fixture is blob `a178a5bc17772482e85bcebb8cda718d3d9fe778`; its receipt SHA-256 is `51038edf52fce84bcc64dce939981309c8c50ee0831041cf496668df6511565a`.

| Closed gate | What the frozen record establishes |
|---|---|
| [Portable receipt](../system_one_recipient_stdio_journey/README.md) | **11 actual recipient processes**, with three separately observed upstream receiver processes. Two verified views, one pending/current-unavailable, and eight generic refusals. No native callback or pickup runs in this gate. |
| [OpenCode callback receipt](../opencode_recipient_callback_journey/README.md) | **9/9 bounded frozen-frame arms**, not nine end-to-end pickup runs. 10 native process launches, 9 native tool calls, 19 deterministic local callback observations, and 4 actual recipient children. Input is independently frozen synthetic System One output. |
| [Independent composed receipt](../p4_continuous_delivery_independent/README.md) | **Two real arms in one launcher invocation**. Each ran one actual stock pickup, System One receiver, pinned OpenCode process and portable recipient, plus a separate stock-source witness. Exact LF-framed pickup stdout became System One stdin; actual no-LF System One stdout became fresh native callback and recipient ingress. Complete: current C3 exactly shows **12 L** and **calibrate north tap**, not historical 18 L. Lag: a genuine later commit with the unchanged C3 publication pointer reports `PUBLICATION_LAG`; the job remains pending without current proof, cut, value or history fallback. |

The source review, kernel containment and unchanged protected inventory establish boundaries, **not zero attempted operations**. No same-recipient attempt counter or syscall read/write trace was measured; the composed field is `null`. Layout/storage identity, notices, fresh tool IDs and enrollment digests are per-run; compare exact independently frozen pins within one run, not raw instance receipts across fresh setups. No live freshness, action/ACK/retry, model/provider judgment, production custody or rollout is implied.

## Verify recorded evidence without executing it

In a local checkout containing these Git objects, independently form an expected manifest from the reservation, Git parent links and separately inspected source/receipt pins. Do not accept a digest supplied by the offered receipt. Run the **new** verifier only:

```sh
python3 -B research/system_one_offline_handoff_package/verify.py \
  --git-dir "$(git rev-parse --absolute-git-dir)" \
  --expected-manifest /path/to/independent-expected-manifest.json
```

The optional `--composed-receipt` checks a disposable local copy against the fixed Git receipt. Form a separate one-byte-altered copy outside the checkout and use the same inputs; it must exit 2 with no stdout. The checker only reads its manifest, the independent expectation, optional receipt bytes and its fixed local Git objects. It checks parent links, Git blob IDs, SHA-256 pins and receipt count separation. It does not run an old fixture, open an OpenCode configuration or inspect the installed host binary. A missing object fails without a fetch. Exit 0 is receipt-byte verification only.

## Historical commands, for reference only

The earlier runs used an offline macOS host, already installed MCP-capable Python 3.11+, `/usr/bin/sandbox-exec`, and the reviewed existing code and disposable fixtures. Native arms used `/opt/homebrew/bin/opencode` 1.18.18, SHA-256 `4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422`, with a file-local deterministic provider-interface double and no network, credentials, downloads or default reconfiguration. These commands document provenance; **this package does not authorize their execution**:

- `python -B -m research.system_one_recipient_stdio_journey.runner --candidate-sha e55e0e53075e1a4cc5615ad0a6abacf585fdcabe --candidate-source-sha256 2abde600900ab9a57b6f93f1f5468a15826257d1851d2ff7008368de9eb753f7`
- `python -B -m research.opencode_recipient_callback_journey.runner`
- `python -B -m research.p4_continuous_delivery_independent.runner`

Separate gates remain: exact native receiving approval and authorized read-only scope; independently trusted current record and publication/catalog identity; isolated human-pilot custody and usefulness; production load/recovery and any default change or merge. The [P1 approval audit](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7614474674) found neither exact approval; build/run stays blocked. This package does not dispatch P2/P3, change paper #13, or infer any live roster.

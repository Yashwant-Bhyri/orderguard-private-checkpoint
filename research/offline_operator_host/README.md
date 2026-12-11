# Offline operator host preflight

Read-only prerequisite inspection for the proposed single-review launcher, not a review or run. From the candidate checkout:

    python3 -I -B research/offline_operator_host/preflight.py

Checks macOS, Python 3.11+, MCP discoverability, the existing sandbox executable, and the exact OpenCode binary previously reviewed in the [composed research receipt](../p4_continuous_delivery_independent/README.md). No subprocess, provider, download, private configuration read, fixture read, or application start. Does not verify sandbox behavior, MCP import/runtime compatibility, operator authority, or fixture validity. Present prerequisites do not approve launching. A bounded check of the new module only:

    python3 -B -m unittest research.offline_operator_host.test_preflight

This diagnostic is not the P3 launch failure mapper, enrollment validator, frozen evidence verifier, or composed entry point. Read-only inspection will not establish that the eventual operator command and receiving boundary work. Keep the accepted two-arm research launcher and all product defaults unchanged.

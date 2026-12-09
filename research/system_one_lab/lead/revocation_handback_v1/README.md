# Unsent owner handback: earlier checks and final local authority

Run from the fork root:

    .venv/bin/python -I -B research/system_one_lab/lead/revocation_handback_v1/project.py observed --expected-book A --expected-original paper-original
    .venv/bin/python -I -B research/system_one_lab/lead/revocation_handback_v1/project.py ledger-only --expected-book A --expected-original paper-original

The first includes the same-instance retained SDK/receiver return. It supports the earlier positive local precheck and the later local rejection after simulated revocation. The second is an actual independent ledger-only read of the same caller anchor and cut; it contains neither the retained return nor the earlier precheck. It supports revocation, no matching local order, and zero residual reserve for this request at that cut. It cannot establish per-order denial from the ledger because none was independently recorded. Neither is a venue outcome, account-wide cash statement, fresh permission or message delivery.

Optional `--operator-control` separately reads the enrolled disjoint fictional scope and shows only an operator finding: its own receiver generation recorded a simulated fill. It does not alter the owner draft, identify another person's account, or demonstrate universal noninterference. The preceding raw source's native fixtures and core checks live upstream; none are copied here. All display JSON in this directory is a synthetic, normalized downstream readout with bounded fields, no raw logs, private account data, prompts, credentials, order submission command or external destination. The code touches no source store or observer.

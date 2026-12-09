# What changed when the paper source reported 15 instead of 16?

**What the receiver recorded:** It issued a signed original for **16 SYN**. The receipt and the native paper order row stayed unchanged throughout this exercise.

**What a separately enrolled source reported:** The same local issuer had a narrowly granted role to propose a replacement for that exact execution. The first named shadow-inbox cut contained no proposal. A later cut contained one signed proposal for **15 units as the replacement size**, not 15 extra units and not a booking. The issuer stated an earlier effective time; it was first visible to the inbox at the later cut. A repeated copy did not count twice. Two alternative, conflicting proposals produced no selected amount.

**What you cannot conclude:** No revised native order total, live venue activity, position change, released cash, additional buying power, owner delivery or authority. The two cuts are finite local views, not proof of everything ever sent. Scope or source binding failure suppresses the entire operator view. The separate prior-campaign 40-unit original is available only as its own historical control.

From the project root:

    d=research/system_one_lab/lead/paper_correction_shadow_handback_v1
    .venv/bin/python -I -B "$d/read.py" shadow-before
    .venv/bin/python -I -B "$d/read.py" shadow-later
    .venv/bin/python -I -B "$d/read.py" shadow-repeat
    .venv/bin/python -I -B "$d/read.py" shadow-fork
    .venv/bin/python -I -B "$d/read.py" shadow-wrong-scope
    .venv/bin/python -I -B "$d/test_prearrival.py"
    .venv/bin/python -I -B "$d/test_shadow.py"

Optional `--expected-original`, `--expected-scope`, `--expected-cut` check the selected binding; they are not a login mechanism. The captured-shadow route binds producer-verified outputs to the enrolled role, original and local database bytes and the named, digest-committed inbox. It uses retained public artifacts, not a signing key, service or trading interface. The operator tests compare against an independent closed-file reader's frozen observation, not developer-authored expected transactions. Invalid input that carries a partially verified original will not expose that original through this interface.

# Callback seam candidate (synthetic only)

This adds an isolated v3-shaped callback adapter and a child-side stdin
observer around the unchanged single-review receiver. It does not modify
the existing OpenCode launcher. It consumes one matching tool-role result
per issued-callback object and sends its exact UTF-8 bytes (including LF)
to a fresh Python process. The private child observer measures bytes read
by the receiver, not bytes merely written by the parent. The parent checks
the child's exit and measured stdin against the callback and returns the
actual stdout and corresponding view. A refusal before stdin read does
not acquire a transport proof or display. No expected view, verdict, or
callback bytes are provided by admission. The independently pinned observer
still must establish provenance outside this adapter.

Run the new synthetic checks from the root:

    python3 -B -m unittest -v research.offline_single_review_receiver.test_transport

The exact v3 launcher base `15dbad49a31a1818f0dd50270926aa598c106f3f` has
separate cutover requirements: its callback adapter filters by `OG_EXPECT`
and the old wire schema; its bridge assumes the prior CLI and ingress
FD protocol; its terminal compares against an enrolled expected status
and rows. The test seam here is not wired into those entry points. An
integration owner still needs real launcher-owned callback provenance,
the actual enrollment and observation from an independent source, and
one review of the live-path receipt and projection before making any
claim about OpenCode or the operator display. A process-local spent bit
does not prove durable attempts or retry protection across a restart.

All output objects in this adapter, including exact stdout, are internal
to the synthetic harness; do not treat them as a public display projection
or publish fixture bytes. No OpenCode session, browser, network, protected
host, production release, gate authorization, or action is established.

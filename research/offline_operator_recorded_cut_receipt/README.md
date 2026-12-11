# Synthetic recorded-cut receipt consumer

This is the separate, pure consumer model for the reviewed
[`a471adad` rehearsal capsule](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/commit/a471adad8fcfd9b959fe8ffdf8b851dfe6a0ceb1).
The 12-member mixed capsule and classifier are not modified or accepted here.
The 81,920-byte package identity, its 13 sorted regular members (type, length,
SHA-256), the bootstrap and closure, and the exact 411-byte LF receipt are
fixed; the member pins come from reviewed Git blobs, not package execution.

`classify` consumes **injected synthetic records**. With no replay or partial
enrollment, matching saved bytes get only historical fixture correspondence.
A fresh modeled replay requires a distinct, pre-enrolled invocation: archive,
immutable extraction before and after, exact bootstrap and closure, externally
pinned Node identity and startup descriptor, owned stdout and stderr with
complete natural EOF, and normal process exit, all under one reviewer,
invocation, and clock window. The startup descriptor is assumed to come from
independent trusted enrollment, with the specific entry and working directory
already agreed; this model does not inspect either. No terminal evidence from a
prior or other invocation can complete the current one. Exact stdout with
exit 0 gives the synthetic replay diagnostic. Both streams empty with exit 2
give a separate synthetic refusal diagnostic; this does not attribute why a
process refused. All other or incomplete combinations remain unverified.

It opens no files, archive, process or network connection. It cannot
authenticate inputs, operator independence, immutability, the runtime, actual
delivery, evidence currentness, or authority. It is not browser, physical host,
protected reopening, native, PREP, or RUN evidence.

```sh
python3 -B -m unittest -v research.offline_operator_recorded_cut_receipt.test_consumer_model
```

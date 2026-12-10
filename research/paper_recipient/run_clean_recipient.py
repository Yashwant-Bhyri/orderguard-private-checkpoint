"""Verify a single real synthetic held event in a credential-free recipient process."""
import argparse
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
SANDBOX = "/usr/bin/sandbox-exec"
DENY = '(version 1) (allow default) (deny network*)'
VERIFIED = "verified_historical_held_event_at_exact_head"


class Invalid(RuntimeError):
    pass


def need(ok, reason):
    if not ok:
        raise Invalid(reason)


def digest(data):
    return sha256(data).hexdigest()


def copy_bounded(source, destination, producer_root, maximum):
    p = source.resolve(strict=True)
    need(p == source and p.is_relative_to(producer_root) and p.is_file(),
         "TRANSFER_INPUT_NOT_A_LOCAL_REGULAR_FILE")
    with p.open("rb") as f:
        raw = f.read(maximum + 1)
    need(0 < len(raw) <= maximum, "TRANSFER_INPUT_SIZE")
    with destination.open("xb") as f:
        f.write(raw)
    destination.chmod(0o400)
    return raw


def invoke(args, *, cwd, env, profile=None):
    prefix = [SANDBOX, "-p", profile] if profile is not None else []
    return subprocess.run([*prefix, *args], cwd=cwd, env=env, capture_output=True, check=False, timeout=90)


def json_run(args, *, cwd, env, expected, profile=None):
    result = invoke(args, cwd=cwd, env=env, profile=profile)
    need(result.returncode == expected, "UNEXPECTED_FIXTURE_OR_RECIPIENT_EXIT")
    return json.loads(result.stdout)


def run():
    need(sys.platform == "darwin" and Path(SANDBOX).is_file(), "ISOLATED_MAC_SANDBOX_REQUIRED")
    node = shutil.which("node")
    need(node is not None, "EXISTING_NODE_REQUIRED")
    with tempfile.TemporaryDirectory(prefix="og-clean-recipient-") as temp:
        root = Path(temp).resolve()
        senders = root / "synthetic-producer"
        senders.mkdir()
        stage = root / "recipient"
        stage.mkdir()
        env = {"HOME": str(stage), "TMPDIR": str(stage), "PATH": os.defpath}
        expiry = (datetime.now(timezone.utc) + timedelta(minutes=15)).isoformat(timespec="milliseconds").replace("+00:00", "Z")
        setup_env = {**env, "HOME": str(senders), "TMPDIR": str(senders),
                     "PATH": os.pathsep.join((str(Path(node).parent), os.defpath)),
                     "ORDERGUARD_DISABLE_LOCAL_ENV": "1", "OG_RECIPIENT_FIXTURE_EXPIRY": expiry}
        roots = (senders / "target", senders / "other")
        # The producer pins its own child profiles: localhost-only for stock,
        # no networking for its separate raw observer. macOS cannot nest them.
        manifests = [json_run([node, "--no-warnings", str(HERE / "producer.mjs"), "--out", str(d)],
                              cwd=senders, env=setup_env, expected=0) for d in roots]
        marker = senders / "synthetic-marker.txt"
        marker.write_text("not a writer credential")
        deny_sources = DENY + " (deny file-read* (subpath " + json.dumps(str(senders)) + ")) (deny file-write*)"
        control = [node, "-e", "const fs=require('node:fs');try{fs.readFileSync(process.argv[1]);process.exit(0)}"
                   "catch(e){process.exit(e.code==='EPERM'||e.code==='EACCES'?19:20)}", str(marker)]
        need(invoke(control, cwd=stage, env=env, profile=DENY).returncode == 0
             and invoke(control, cwd=stage, env=env, profile=deny_sources).returncode == 19,
             "RECIPIENT_SOURCE_READ_ISOLATION_UNVERIFIED")
        marker_target = stage / "disposable-write-control"
        writes = [node, "-e", "const fs=require('node:fs');try{fs.writeFileSync(process.argv[1],'test');process.exit(0)}"
                  "catch(e){process.exit(e.code==='EPERM'||e.code==='EACCES'?19:20)}", str(marker_target)]
        need(invoke(writes, cwd=stage, env=env, profile=DENY).returncode == 0, "WRITE_CONTROL_UNVERIFIED")
        marker_target.unlink()
        need(invoke(writes, cwd=stage, env=env, profile=deny_sources).returncode == 19
             and not marker_target.exists(), "RECIPIENT_WRITE_ISOLATION_UNVERIFIED")
        local_verifier = stage / "verify.mjs"
        local_verifier.write_bytes((HERE / "verify.mjs").read_bytes())
        local_verifier.chmod(0o400)

        def stage_fixture(name, sender, manifest):
            paths = {"bundle": "handoff/bundle.json", "sourcePublicKey": "handoff/source-public.pem",
                     "expectation": "witness/expectation.json"}
            need(manifest["schema"] == "og.paper-recipient-fixture/v1"
                 and all(manifest[k] == v for k, v in paths.items()), "UNEXPECTED_TRANSFER_MATERIAL")
            need({p.relative_to(sender).as_posix() for p in sender.rglob("*") if p.is_file()} == set(paths.values()),
                 "PRODUCER_LEFT_ADDITIONAL_TRANSFER_FILES")
            bundle = stage / f"{name}.bundle"
            key = stage / f"{name}.pub"
            expected = stage / f"{name}.expected.json"
            copy_bounded(sender / paths["bundle"], bundle, sender, 16384)
            copy_bounded(sender / paths["sourcePublicKey"], key, sender, 1024)
            raw = copy_bounded(sender / paths["expectation"], expected, sender, 4096)
            pin = digest(raw)
            need(pin == manifest["expectationSha256"], "FIXTURE_TRUSTED_PIN_HANDOFF_MISMATCH")
            return bundle, key, expected, pin, json.loads(raw)

        target, other = [stage_fixture(n, d, m) for n, d, m in zip(("target", "other"), roots, manifests)]
        need(target[4]["orderId"] == other[4]["orderId"]
             and target[4]["scope"]["ledgerId"] != other[4]["scope"]["ledgerId"],
             "SAME_ORDER_SEPARATE_GENERATION_CONTROL_MISSING")

        def verify(bundle, key, expect, pin, code):
            return json_run([node, str(local_verifier), "--bundle", str(bundle), "--source-pub", str(key),
                             "--expectation", str(expect), "--expectation-sha256", pin],
                            cwd=stage, env=env, expected=code, profile=deny_sources)

        baseline = {p.name: digest(p.read_bytes()) for p in stage.iterdir()}
        for fixture in (target, other):
            matched = verify(*fixture[:4], 0)
            need(matched["status"] == VERIFIED and matched["actionAuthority"] is False
                 and matched["identity"]["exactNativeHead"] == fixture[4]["exactHead"],
                 "AUTHENTIC_OCCURRENCE_WAS_NOT_VERIFIED")
        controls = {
            "foreign_proof_correct_public_key": verify(other[0], target[1], target[2], target[3], 3),
            "foreign_bundle_and_signer": verify(other[0], other[1], target[2], target[3], 3),
            "missing_bundle": verify(stage / "absent.bundle", target[1], target[2], target[3], 3),
            "wrong_expectation_pin": verify(*target[:3], "0" * 64, 3),
        }
        need(all(row == {"status": "unavailable", "identity": None, "actionAuthority": False}
                 for row in controls.values()), "UNVERIFIED_OCCURRENCE_WAS_NOT_WITHHELD")
        need({p.name: digest(p.read_bytes()) for p in stage.iterdir()} == baseline, "RECIPIENT_FILES_CHANGED")
        return {"schema": "og.clean-paper-recipient-fixture/v1", "authentic_historical_occurrences": 2,
                "refused": sorted(controls), "producer_tree_denied_to_recipient": True,
                "recipient_write_denial_measured": True,
                "recipient_files_unchanged": len(baseline), "writer_credentials_transferred": False,
                "sqlite_images_transferred": False, "actual_external_custody_proven": False,
                "live_currentness_proven": False, "authorizes_action": False}


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    try:
        print(json.dumps(run(), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, Invalid, subprocess.SubprocessError) as exc:
        print(json.dumps({"status": "FIXTURE_UNAVAILABLE",
                          "reason": str(exc) if isinstance(exc, Invalid) else type(exc).__name__}))
        raise SystemExit(1)

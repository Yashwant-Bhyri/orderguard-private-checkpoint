"""Independent held-open window-tail probe using the same public preflight call."""
from pathlib import Path
import argparse, hashlib, json
from preflight import run

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--output", type=Path)
    args=ap.parse_args()
    # The first service takes longer than the entire one-second offered window.
    # Correct accounting can neither make those offers vanish nor silently count
    # their post-window completion as an on-time service throughput result.
    r=run(preload=2048, seconds=1, stall_ms=1500)
    checks={
        "all_65_offered_in_window":r["offered_through_window_end"]==65,
        "no_acks_in_window":r["acks_through_window_end"]==0,
        "all_65_outstanding_at_window_end":r["outstanding_at_window_end"]==65,
        "all_eventually_reconciled":r["invariants_pass"] and r["persisted_results_after_reopen"]==65,
        "post_window_drain_measured":r["last_ack_after_window_end_ms"]>=500,
    }
    doc={"scope":"negative timing control; not product throughput","preflight_sha256":hashlib.sha256(Path(__file__).with_name("preflight.py").read_bytes()).hexdigest(),"checks":checks,"run":r}
    rendered=json.dumps(doc,indent=2,sort_keys=True)+"\n"
    if args.output: args.output.write_text(rendered)
    else: print(rendered,end="")
    return 0 if all(checks.values()) else 1
if __name__=="__main__":
    raise SystemExit(main())

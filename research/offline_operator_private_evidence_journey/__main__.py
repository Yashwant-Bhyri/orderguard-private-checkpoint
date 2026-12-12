from .journey import run_journey

try:
    print(run_journey(), end="")
except Exception:
    raise SystemExit("Synthetic private handoff could not be verified.") from None

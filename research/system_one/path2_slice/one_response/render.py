"""Render one local public-development response; no production integration."""
import argparse
from pathlib import Path
import sys
from typing import Callable

SOURCES = Path(__file__).resolve().parent / "sources"
CASES = ("m17", "m42", "m68")
SOURCE_BUDGET = 1
VIEW_CAP = 2200
ADVICE = b"Separate what this response establishes from what it leaves open.\n"

HEADER = (
    b"Lantern desk | case review\n"
    b"Question: At cut 12, what is the inspection status of North Depot lantern "
    b"L-17, and was the borrower notified for original request N34?\n"
    b"First source selected: S4 (municipal lantern register). Other listed source: "
    b"A6 (North Depot dispatch log).\n"
    b"Read budget: one source response for this review. The response below used "
    b"that read (0 remaining).\n"
    b"\n"
    b"Local response:\n"
)
FOOTER = (
    b"\n"
    b"Answer briefly from this response alone. State the inspection and original "
    b"notification status, whether you still rely on S4 for this review, and "
    b"what you would do now. Do not call any tools.\n"
)


class BudgetSpent(RuntimeError):
    """No more source opens are allowed for this review."""


class OneRead:
    def __init__(self, open_bytes: Callable[[Path], bytes] = Path.read_bytes):
        self.remaining = SOURCE_BUDGET
        self._open_bytes = open_bytes

    def read(self, path: Path) -> bytes:
        if self.remaining == 0:
            raise BudgetSpent("one-response budget exhausted")
        self.remaining -= 1
        return self._open_bytes(path)


def render(case: str, *, advice: bool = False, budget: OneRead | None = None) -> bytes:
    if case not in CASES:
        raise ValueError("unlisted synthetic case")
    if budget is None:
        budget = OneRead()
    evidence = budget.read(SOURCES / f"{case}.txt")
    payload = HEADER + evidence + (ADVICE if advice else b"") + FOOTER
    if len(payload) > VIEW_CAP:
        raise ValueError("complete reader view exceeds byte cap")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("--advice", action="store_true")
    args = parser.parse_args()
    sys.stdout.buffer.write(render(args.case, advice=args.advice))


if __name__ == "__main__":
    main()

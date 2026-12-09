"""Small independent paper-only decision projection; all quantities are integer cents."""
from __future__ import annotations
from dataclasses import dataclass, field
import json


@dataclass
class Book:
    cap: int = 100_000
    spent: int = 0
    held: dict = field(default_factory=dict)
    waiting: dict = field(default_factory=dict)
    revoked: bool = False
    release_reason: str | None = None

    @property
    def room(self):
        return self.cap - self.spent - sum(self.held.values())

    def step(self, kind, order_id=None, cents=None):
        if self.revoked:
            return "mandate_revoked"
        if kind == "wait_review":
            self.waiting[order_id] = cents
            return "waiting"
        if kind == "approve_review":
            cents = self.waiting.pop(order_id)
            kind = "fill"
        if kind in ("fill", "reserve_step_up"):
            if cents > self.room:
                return "cap"
            if kind == "fill":
                self.spent += cents
                return "filled"
            self.held[order_id] = cents
            return "reserved"
        if kind == "invalid_approval":
            return "approval_invalid"
        if kind == "revoke_local":
            self.revoked = True
            self.release_reason = "mandate_revoked" if self.held else None
            self.held.clear()
            return "revoked"
        raise ValueError(kind)

    def cut(self, name, *event):
        outcome = self.step(*event)
        return [name, outcome, self.spent, sum(self.held.values()), self.room, self.release_reason]


def tape():
    w = Book()
    n = Book()
    return [
        w.cut("wait_for_review", "wait_review", "a", 60_000),
        w.cut("other_can_take_500", "fill", "b", 50_000),
        w.cut("review_approval_must_fit_now", "approve_review", "a"),
        n.cut("step_up_held", "reserve_step_up", "a", 60_000),
        n.cut("other_500_no_longer_fits", "fill", "b", 50_000),
        n.cut("unverified_approval_no_release", "invalid_approval", "a"),
        n.cut("exactly_400_still_fits", "fill", "c", 40_000),
        n.cut("local_revocation_cancels_only_hold", "revoke_local"),
        n.cut("cancelled_capacity_is_not_authority", "fill", "d", 100),
    ]

if __name__ == "__main__":
    print(json.dumps(tape(), indent=2))

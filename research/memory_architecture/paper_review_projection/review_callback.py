"""Exercise the real resolve_hold method with an instrumented, keyless admission boundary.

Deliberately does not exercise contract verification, full admission, or hold creation.
"""
from threading import RLock
from types import SimpleNamespace
from orderguard_autonomy.admission import AdmissionController


def run(will_approve, available, expected):
    req = SimpleNamespace(cents=60_000)
    calls = []
    def admit(observed, reviewed):
        assert observed is req
        calls.append((reviewed, available))
        return 'allowed' if observed.cents <= available else 'cap'
    stub = SimpleNamespace(ledger=SimpleNamespace(lock=RLock()), held={'review-1': req}, admit=admit)
    result = AdmissionController.resolve_hold(stub, 'review-1', approve=will_approve)
    assert result == expected and not stub.held
    assert calls == ([(True, available)] if will_approve else [])
    return (will_approve, available, result, len(calls))


if __name__ == '__main__':
    print("approve, current room (cents), admission-boundary result, fresh calls")
    for args in [(False, 100_000, None), (True, 50_000, 'cap'), (True, 60_000, 'allowed')]:
        print(run(*args))

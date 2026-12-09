"""Read-only projection of a live, controller-owned review entry; unknown != released."""
from orderguard_autonomy.admission import Admission, Decision


def review_projection(controller, receipt, expected_request):
    def unavailable(reason):
        return dict(kind='unavailable', reason=reason, reservedCents=None, grantsAuthority=False)

    # Caller supplies a local producer-bound receipt from admission. Not a decoder for remote JSON.
    if not isinstance(receipt, Admission) or receipt.decision is not Decision.HOLD or not receipt.order_id:
        return unavailable('not_local_hold_receipt')
    if receipt.certificate is not None or receipt.reservation_id is not None:
        return unavailable('conflicting_reservation_evidence')
    with controller.ledger.lock:
        if expected_request is None or controller.held.get(receipt.order_id) is not expected_request:
            return unavailable('no_current_wait_entry')
        return dict(source='python_admission', kind='awaiting_review', reservedCents=0,
                    releaseReason=None, grantsAuthority=False)

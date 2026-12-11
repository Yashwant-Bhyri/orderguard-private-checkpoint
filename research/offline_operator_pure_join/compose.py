"""Optional inert glue from independently checked PREP facts to pure plan bytes."""
import hmac
import json

from ..offline_operator_materializer.plan import Case, Role, Sealed, build_pair
from ..offline_operator_package_inventory.prep_entry import InertPreparedPair, prepare_inert
from ..offline_operator_package_inventory.prep_verify import Refused
from .oracle import LANES, digest, json_bytes, tagged

MAX_SYNTHETIC_FRAME = 65536


def asset_name(lane):
    return "inert:/observations/ceramics-" + lane


def _sealed(record, terminal_lf=False):
    raw = json_bytes(record) + (b"\n" if terminal_lf else b"")
    return Sealed(raw, digest(raw))


def _decode(lane, expected_sha256, offered):
    if type(offered) is not tuple or len(offered) != 2:
        raise Refused("synthetic PREP envelope unavailable")
    raw, signature = offered
    if (type(raw) is not bytes or not 0 < len(raw) <= MAX_SYNTHETIC_FRAME
            or type(signature) is not str or not signature.isascii()
            or not hmac.compare_digest(digest(raw), expected_sha256)
            or not hmac.compare_digest(tagged(raw, lane), signature)):
        raise Refused("synthetic PREP envelope unavailable")
    frame = json.loads(raw)
    if frame["lane"] != lane or json_bytes(frame) != raw:
        raise Refused("synthetic PREP envelope unavailable")
    return Case(
        root=frame["root"], plan_path=frame["plan_path"], run_id=frame["run_id"],
        roles={key: Role(path, _sealed(record)) for key, (path, record) in frame["roles"].items()},
        wires={key: _sealed(record, terminal_lf=key == "pickup") for key, record in frame["wires"].items()},
        observed=_sealed(frame["observation"]), census=_sealed(frame["census"]),
    )


def prepare_synthetic_pair(approval_bytes, approval_pin, *, read_facts, read_envelope):
    """Produce an inert pair or no pair; supplied callbacks only return data."""

    def pure_callback(_handoff):
        # The accepted entry already compared these exact approval bytes to
        # both the independently pinned digest and injected observations.
        manifest = json.loads(approval_bytes)
        approved_assets = {row["origin"]: row["sha256"] for row in manifest["assets"] if row["mode"] == "READ"}
        cases = []
        for lane in LANES:
            expected = approved_assets[asset_name(lane)]
            cases.append(_decode(lane, expected, read_envelope(lane)))
        return InertPreparedPair(*build_pair(*cases))

    return prepare_inert(approval_bytes, approval_pin, read_observed=read_facts, fake_prepare=pure_callback)

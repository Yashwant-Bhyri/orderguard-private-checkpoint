"""Verify-only bootstrap for the injected, inert PREP entry."""
from dataclasses import dataclass
import hashlib
import hmac
import json
import re

ENTRY = "research/offline_operator_package_inventory/prep_entry.py"
BOOTSTRAP = "research/offline_operator_package_inventory/prep_verify.py"
SCHEMA = "og.offline-operator.inert-prep-facts/v1"
MAX_MANIFEST = 131072
DIGEST = re.compile(r"[0-9a-f]{64}")
LABEL = re.compile(r"[A-Za-z0-9_.+-]{1,128}")
ORIGIN = re.compile(r"inert:/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*")


class Refused(ValueError):
    """The inert entry received no authority to call its setup double."""


@dataclass(frozen=True)
class VerifiedPrep:
    stage: str
    manifest_sha256: str
    nomination: str


def need(condition):
    if not condition:
        raise Refused("inert PREP dependency closure refused")


def digest(value):
    return type(value) is str and DIGEST.fullmatch(value) is not None


def label(value):
    return type(value) is str and LABEL.fullmatch(value) is not None


def origin(value):
    return (type(value) is str and 0 < len(value) <= 512
            and ORIGIN.fullmatch(value) is not None
            and not {".", ".."}.intersection(value.split("/")))


def exact(value, keys):
    need(type(value) is dict and set(value) == set(keys.split()))
    return value


def pairs(items):
    result = dict(items)
    need(len(result) == len(items))
    return result


def rows(values, keys, nonempty=False):
    need(type(values) is list and (bool(values) or not nonempty))
    return [exact(row, keys) for row in values]


def unique(values):
    need(len(set(values)) == len(values))


def read_canonical(raw):
    need(type(raw) is bytes and 0 < len(raw) <= MAX_MANIFEST)
    try:
        facts = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs)
        canonical = json.dumps(facts, sort_keys=True, separators=(",", ":"),
                               ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (ValueError, TypeError, RecursionError):
        raise Refused("inert PREP dependency closure refused") from None
    need(raw == canonical)
    return facts


def check_facts(value):
    m = exact(value, "schema stage nomination interpreter dependencies search_roots assets command")
    need(m["schema"] == SCHEMA and m["stage"] == "PREP")

    n = exact(m["nomination"], "entry_path entry_sha256 bootstrap_path bootstrap_sha256")
    need(n["entry_path"] == ENTRY and n["bootstrap_path"] == BOOTSTRAP
         and digest(n["entry_sha256"]) and digest(n["bootstrap_sha256"]))

    py = exact(m["interpreter"], "origin sha256 abi stdlib_sha256 sqlite")
    need(origin(py["origin"]) and digest(py["sha256"]) and label(py["abi"])
         and digest(py["stdlib_sha256"]))
    sqlite = exact(py["sqlite"], "origin sha256 journal_mode")
    need(origin(sqlite["origin"]) and digest(sqlite["sha256"]) and sqlite["journal_mode"] == "DELETE")

    names, modules = [], []
    for package in rows(m["dependencies"], "distribution installed_sha256 selected"):
        need(label(package["distribution"]) and digest(package["installed_sha256"]))
        names.append(re.sub(r"[-_.]+", "-", package["distribution"].casefold()))
        for mod in rows(package["selected"], "module loader origin sha256", nonempty=True):
            need(label(mod["module"]) and label(mod["loader"]) and origin(mod["origin"])
                 and digest(mod["sha256"]))
            modules.append(mod["module"])
    unique(names)
    unique(modules)

    roots = rows(m["search_roots"], "origin sha256", nonempty=True)
    for root in roots:
        need(origin(root["origin"]) and digest(root["sha256"]))
    unique([row["origin"] for row in roots])

    assets = rows(m["assets"], "origin mode sha256")
    for asset in assets:
        need(origin(asset["origin"]) and (
            (asset["mode"] == "READ" and digest(asset["sha256"])) or
            (asset["mode"] == "CREATE" and asset["sha256"] is None)))
    unique([row["origin"] for row in assets])

    command = exact(m["command"], "entry operation dispatch children")
    need(command == {
        "entry": ENTRY,
        "operation": "prepare_fake_healthy_lag",
        "dispatch": "injected_only",
        "children": [],
    })


def verify_inert_prep(approval_bytes, approval_pin, read_observed):
    """Authenticate the separately pinned exact input before observing the double.

    The caller models an authenticated approval channel and a read-only
    observation. Neither the bytes nor this function proves real custody.
    """
    need(type(approval_bytes) is bytes and 0 < len(approval_bytes) <= MAX_MANIFEST
         and digest(approval_pin))
    need(hmac.compare_digest(hashlib.sha256(approval_bytes).hexdigest(), approval_pin))
    check_facts(read_canonical(approval_bytes))
    need(callable(read_observed))
    try:
        observed = read_observed()
    except Exception:
        raise Refused("inert PREP observation unavailable") from None
    # Exact raw equality includes ordered roots, source and installed bytes,
    # dependency membership and each origin, assets, and closed dispatch.
    # No separate parser, fallback, or mutable interpreted manifest crosses.
    need(type(observed) is bytes and len(observed) == len(approval_bytes)
         and hmac.compare_digest(observed, approval_bytes))
    return VerifiedPrep("PREP", approval_pin, ENTRY)

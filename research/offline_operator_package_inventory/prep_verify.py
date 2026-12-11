"""Verify-only bootstrap for the injected, inert PREP entry."""
from dataclasses import dataclass
import hashlib
import hmac
import json
import re

ENTRY = "research/offline_operator_package_inventory/prep_entry.py"
BOOTSTRAP = "research/offline_operator_package_inventory/prep_verify.py"
SCHEMA = "og.offline-operator.inert-prep-facts/v2"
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


@dataclass(frozen=True)
class ClosedPrep:
    handoff: VerifiedPrep
    healthy_sha256: str
    lag_sha256: str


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


def inside(file_origin, root_origin):
    return origin(file_origin) and file_origin.startswith(root_origin + "/")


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
    m = exact(value, "schema stage nomination host_profile interpreter dependencies "
              "search_roots assets command expected_plans")
    need(m["schema"] == SCHEMA and m["stage"] == "PREP")

    roots = {}
    for row in rows(m["search_roots"], "origin role sha256", nonempty=True):
        path, role = row["origin"], row["role"]
        need(origin(path) and digest(row["sha256"]) and role in ("runtime", "source", "dependency"))
        need(path not in roots and not any(inside(path, old) or inside(old, path) for old in roots))
        roots[path] = role
    runtime = [path for path, role in roots.items() if role == "runtime"]
    source = [path for path, role in roots.items() if role == "source"]
    need(len(runtime) == 1 and len(source) == 1)

    n = exact(m["nomination"], "entry_path entry_origin entry_sha256 "
              "bootstrap_path bootstrap_origin bootstrap_sha256")
    need(n["entry_path"] == ENTRY and n["bootstrap_path"] == BOOTSTRAP
         and n["entry_origin"] == source[0] + "/" + ENTRY
         and n["bootstrap_origin"] == source[0] + "/" + BOOTSTRAP
         and digest(n["entry_sha256"]) and digest(n["bootstrap_sha256"]))

    host = exact(m["host_profile"], "identity architecture policy_sha256")
    need(label(host["identity"]) and label(host["architecture"]) and digest(host["policy_sha256"]))

    py = exact(m["interpreter"], "origin sha256 abi stdlib_sha256 sqlite")
    need(inside(py["origin"], runtime[0]) and digest(py["sha256"]) and label(py["abi"])
         and digest(py["stdlib_sha256"]))
    sqlite = exact(py["sqlite"], "origin sha256 journal_mode")
    need(inside(sqlite["origin"], runtime[0]) and digest(sqlite["sha256"]) and sqlite["journal_mode"] == "DELETE")

    names, modules = [], []
    for package in rows(m["dependencies"], "distribution installed_sha256 selected"):
        need(label(package["distribution"]) and digest(package["installed_sha256"]))
        names.append(re.sub(r"[-_.]+", "-", package["distribution"].casefold()))
        for mod in rows(package["selected"], "module loader origin search_root sha256", nonempty=True):
            # File-backed inert selection only. Builtins, namespaces,
            # dynamic/extensible loaders, and physical resolution are outside this model.
            root_ref = mod["search_root"]
            need(origin(root_ref) and roots.get(root_ref) == "dependency"
                 and label(mod["module"]) and mod["loader"] == "inert_loader"
                 and inside(mod["origin"], root_ref) and digest(mod["sha256"]))
            modules.append(mod["module"])
    unique(names)
    unique(modules)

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
    pair = exact(m["expected_plans"], "healthy_sha256 lag_sha256")
    need(digest(pair["healthy_sha256"]) and digest(pair["lag_sha256"])
         and pair["healthy_sha256"] != pair["lag_sha256"])
    return pair


def verify_inert_prep(approval_bytes, approval_pin, read_observed):
    """Authenticate the separately pinned exact input before observing the double.

    The caller models an authenticated approval channel and a read-only
    observation. Neither the bytes nor this function proves real custody.
    """
    need(type(approval_bytes) is bytes and 0 < len(approval_bytes) <= MAX_MANIFEST
         and digest(approval_pin))
    need(hmac.compare_digest(hashlib.sha256(approval_bytes).hexdigest(), approval_pin))
    pair = check_facts(read_canonical(approval_bytes))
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
    return ClosedPrep(VerifiedPrep("PREP", approval_pin, ENTRY),
                      pair["healthy_sha256"], pair["lag_sha256"])

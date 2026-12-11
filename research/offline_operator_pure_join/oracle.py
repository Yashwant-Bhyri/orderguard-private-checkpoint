"""Independent stdlib-only synthetic fixture and output oracle. No plan imports."""
from hashlib import sha256
import hmac
import json
import stat

# Deliberately public synthetic key; signs controls, not an owner/custody source.
KEY = b"public-ceramics-prep-pure-join-test-key"
DOMAIN = b"og.synthetic-prep-join/v1\0"
LANES = ("healthy", "lag")
TICK = 507


def json_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def digest(value):
    return sha256(value).hexdigest()


def tagged(raw, lane):
    return hmac.new(KEY, DOMAIN + lane.encode("ascii") + b"\0" + raw, sha256).hexdigest()


def lane_material(lane):
    spec = {
        "healthy": ("azure", 1000, 6, "flow 19 L/s", "flow 16 L/s"),
        "lag": ("amber", 3000, 8, "flow 14 L/s", "flow 12 L/s"),
    }
    book, inode, tip, old_quote, new_quote = spec[lane]
    lag = lane == "lag"
    sc = {"tenant": "ceramics-demo", "book": book, "generation": "trial-v3"}
    root = "/synthetic-no-access/ceramics/" + book
    plan_path = "/synthetic-no-access/pins/" + book + ".plan"
    job, review, leaf = "check-" + book, "review-flow", "airflow"
    owner, reader, shard = "synthetic-potter", "synthetic-reader", "kiln"
    run_id = "ceramics-" + book
    layout_dir = "producer/catalog"
    book_dir = layout_dir + "/oven"
    host = "producer/ledger"
    writer, lock = book_dir + "/writer.sqlite", book_dir + "/publication.json.lock"
    files = {role: digest(f"mock {book} {role}".encode()) for role in ("writer", "jobs", "inbox")}
    prefix, previous = {}, "0" * 64
    for seq in range(1, tip + 1):
        intent = digest(f"synthetic {book} occurrence {seq}".encode())
        head = digest(json_bytes([json_bytes(sc).decode(), seq, previous, intent]))
        prefix[seq] = {"seq": seq, "previous_head": previous, "intent_sha256": intent, "head": head}
        previous = head

    def front(seq):
        return {"committed_seq": seq, "head_sha256": prefix[seq]["head"]}

    sources = {}
    receipts = {}
    for seq, quote in ((4, old_quote), (6, new_quote)):
        snippets = []
        for number, key, text, kind in (
            (seq - 1, leaf, quote, "revision"), (seq, review, "Check ceramic air gate", "decision"),
        ):
            arrival = f"{book}-source-{number}"
            sources[arrival] = f"é {text} / batch {book} {number}"
            lo = len("é ".encode())
            snippets.append({
                "seq": number, "claim_key": key, "source_sha256": digest(sources[arrival].encode()),
                "start": lo, "end": lo + len(text.encode()), "quote": text,
                "span_sha256": digest(text.encode()), "arrival_id": arrival, "producer": owner, "kind": kind,
            })
        body = {
            "schema": "orderguard.decision-memory.route/v1", "cut": {"scope": sc, **front(seq), "effective_tick": TICK},
            "roots": [review], "required": snippets, "optional": [], "optional_truncated": False,
            "status": "RESOLVED", "authorizes_action": False,
        }
        receipts[seq] = {**body, "receipt_sha256": digest(json_bytes(body))}

    allocations = {
        name: i + inode for i, name in enumerate((
            ".", "home", "producer", layout_dir, book_dir, host, "received", writer, lock,
            host + "/jobs.sqlite", host + "/inbox.sqlite",
        ))
    }

    def identity(file):
        return {"device": 13, "inode": allocations[file]}

    enrollment = {
        "schema": "og.memory-native-tool.enrollment/v1", "scope": sc, "producer": owner,
        "effective_tick": TICK, "roots": [review], "query": "", "byte_budget": 4096, "optional_limit": 0,
        "publications": [front(x) for x in range(2, tip + 1, 2)],
    }
    enrollment_pin = digest(json_bytes(enrollment))
    layout = {
        "schema": "og.memory-book-shards.layout/v1", "root_identity": identity(layout_dir),
        "shards": [{"shard_id": shard, "directory": "oven", "scope": sc, "producer": owner,
                    "enrollment_sha256": enrollment_pin, "directory_identity": identity(book_dir),
                    "writer_identity": identity(writer), "lock_identity": identity(lock)}],
    }
    layout_pin = digest(json_bytes(layout))
    prior = digest(f"mock prior receipt {book}".encode())
    subscription = {
        "schema": "og.memory-required-context.subscription/v1", "consumer": reader,
        "shard": shard, "layout_sha256": layout_pin, "prior_receipt_sha256": prior,
    }
    event = "og.memory-required-context.event/v1"
    notice_id = digest(json_bytes({
        "schema": event, "consumer": reader, "shard": shard, "prior_receipt_sha256": prior,
        "scope_layout_sha256": layout_pin, "frontier": front(6),
    }))
    notice = {
        "schema": event, "event_id": notice_id, "invalidated_frontier": front(6),
        "observed_effective_tick": TICK, "reason": "REQUIRED_EVIDENCE_CHANGED", "delivery_state": "PENDING",
    }
    pointer = {"schema": "og.memory-native-tool.publication/v1", "enrollment_sha256": enrollment_pin, **front(6)}
    frontier = {
        "schema": "og.review-job-pickup.frontier/v1", "scope": sc, "shard": shard,
        "layout_sha256": layout_pin, "effective_tick": TICK, **front(6),
    }
    old, new = receipts[4], receipts[6]
    old_pin, new_pin = old["receipt_sha256"], new["receipt_sha256"]
    binding = {"job_id": job, "sibling_id": "unrelated-" + book, "completed_receipt_sha256": old_pin}
    ids = {"scope": sc, "review": review, "job_id": job, "notice_id": notice_id}
    pickup_enroll = {
        "schema": "og.review-job-pickup.enrollment/v1", **ids, "shard": shard, "dependency": leaf,
        "layout_path": "catalog/layout.json", "layout_sha256": layout_pin,
        "subscription_path": "ledger/subscription.json", "subscription_sha256": digest(json_bytes(subscription)),
        "inbox_path": "ledger/inbox.sqlite", "jobs_path": "ledger/jobs.sqlite",
        "jobs_binding_sha256": digest(json_bytes(binding)), "frontier_path": "ledger/frontier.json",
        "effective_tick": TICK, "pending": front(6), "completion": front(4),
        "completed_receipt_sha256": old_pin, "evidence_receipt_sha256": new_pin,
    }
    status = "CURRENT_EVIDENCE_UNAVAILABLE" if lag else "VERIFIED_PICKUP"
    pending = {"status": status, "job_id": job, "notice_id": notice_id, "job_status": "pending", "authorizes_action": False}
    extra = {"message": "current evidence unavailable"} if lag else {
        "historical_completion": {"status": "historical", "receipt": old}, "current_cut": new["cut"],
        "current_proof": new, "changed_source": new["required"][0],
    }
    pickup_wire = {**pending, **extra}
    public = {**pending, **ids, "evidence_only": True}
    receiver_wire = {"schema": "og.system-one-pickup-view/v1", **public, **extra}
    if not lag:
        receiver_wire["source_byte_ranges_independently_checked"] = True
    display_wire = {"schema": "og.system-one-recipient.display/v1", **public,
                    **(extra if lag else {"current_cut": new["cut"], "required": new["required"]})}
    wires = {"pickup": pickup_wire, "system_one": receiver_wire, "display": display_wire}
    pins = {name: digest(json_bytes(record) + (b"\n" if name == "pickup" else b""))
            for name, record in wires.items()}
    rows = [] if lag else new["required"]
    roles = {
        "pickup": ("producer/pickup.json", pickup_enroll),
        "system_one": ("received/system-one.json", {
            "schema": "og.system-one-pickup-receive.enrollment/v1", **ids,
            "producer": owner, "dependency": leaf, "historical_cut": old["cut"], "current_cut": new["cut"],
            "historical_receipt_sha256": old_pin, "current_receipt_sha256": new_pin,
            "wire_sha256": pins["pickup"], "source_text": {} if lag else sources,
        }),
        "recipient": ("received/recipient.json", {
            "schema": "og.system-one-recipient.enrollment/v1", **ids, "run_id": run_id,
            "wire_sha256": pins["system_one"], "status": status, "current_cut": None if lag else new["cut"],
            "required": rows, "source_text": {r["arrival_id"]: sources[r["arrival_id"]] for r in rows},
        }),
        "layout": (layout_dir + "/layout.json", layout), "frontier": (host + "/frontier.json", frontier),
        "pointer": (book_dir + "/publication.json", pointer), "memory_enrollment": (book_dir + "/enrollment.json", enrollment),
        "subscription": (host + "/subscription.json", subscription),
    }
    census = {}

    def add(path, checksum, file_number):
        census[path] = [13, file_number, (stat.S_IFDIR | 0o700) if checksum is None else (stat.S_IFREG | 0o600),
                        11000, 545, 545, 1, checksum]

    path_digests = {writer: files["writer"], lock: digest(b""), host + "/jobs.sqlite": files["jobs"],
                    host + "/inbox.sqlite": files["inbox"]}
    for name, idx in allocations.items():
        add(name, path_digests.get(name), idx)
    for index, (name, material) in enumerate(roles.values(), start=inode+50):
        add(name, digest(json_bytes(material)), index)
    observation = {
        "schema": "og.offline-operator.prep-source-observation/v1", "root": root, "scope": sc, "shard": shard,
        "layout_sha256": layout_pin, "effective_tick": TICK, "writer_path": writer, "file_digests": files,
        "journal_mode_rows": [["delete"]], "prefix": list(prefix.values()),
        "retained_c3_pointer_sha256": digest(json_bytes(pointer)), "job_binding": binding,
        "pending_row": [notice_id, 6, prefix[6]["head"], new_pin], "notice": notice,
        "historical_receipt": old, "current_receipt": new, "source_text": sources,
        "stock_read": {"schema": "og.memory-native-tool.read/v1", "status": "PUBLICATION_LAG" if lag else "RESOLVED",
                       "authorizes_action": False, "packet": None if lag else new},
    }
    return {"lane": lane, "root": root, "plan_path": plan_path, "run_id": run_id, "roles": roles,
            "wires": wires, "census": census, "observation": observation}


def independently_project(material):
    """Serialize the admitted output contract without invoking the constructor."""
    role_path_pin = {name: [path, digest(json_bytes(data))]
                     for name, (path, data) in material["roles"].items()}
    tip = material["observation"]["prefix"][-1]
    return json_bytes({
        "schema": "og.offline-operator.single-review-plan/v3",
        "root": material["root"], "run_id": material["run_id"],
        "pickup": role_path_pin["pickup"], "system_one": role_path_pin["system_one"], "recipient": role_path_pin["recipient"],
        "frontier_sha256": role_path_pin["frontier"][1], "pointer_sha256": role_path_pin["pointer"][1],
        "pins": {k: digest(json_bytes(v) + (b"\n" if k == "pickup" else b"")) for k, v in material["wires"].items()},
        "source": {"writer_seq": tip["seq"], "writer_head": tip["head"], "effective_tick": TICK},
        "inventory_sha256": digest(json_bytes(material["census"])),
    })


if __name__ == "__main__":
    for name in LANES:
        material = lane_material(name)
        frame = json_bytes(material)
        print(name, "assets", digest(frame), "fixture-tag", tagged(frame, name),
              "plan", digest(independently_project(material)))

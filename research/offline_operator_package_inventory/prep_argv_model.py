"""Pure model of the PREP producer argv pin graph. No authority or execution."""
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import json


class Slot(Enum):
    RECORD = "record-locator"
    RECORD_PIN = "record-sha256"
    APPROVAL = "approval-locator"
    APPROVAL_PIN = "approval-sha256"


@dataclass(frozen=True, slots=True)
class Template:
    argv: tuple[str | Slot, ...]
    interpreter_identity: str
    entry_identity: str


@dataclass(frozen=True, slots=True)
class Measurement:
    template_pin: str
    admission: str
    scope: str
    issuer: str
    frozen_selection: str


@dataclass(frozen=True, slots=True)
class Approval:
    template_pin: str
    measurement_pin: str
    admission: str
    scope: str
    issuer: str
    effect_scope: str


@dataclass(frozen=True, slots=True)
class RecordBinding:
    locator: str
    object_identity: str
    custody_identity: str
    content_pin: str


@dataclass(frozen=True, slots=True)
class Enrolled:
    template_pin: str
    measurement_pin: str
    approval_pin: str
    admission: str
    scope: str
    measurer: str
    approver: str
    frozen_selection: str
    effect_scope: str
    record: RecordBinding
    approval: RecordBinding


@dataclass(frozen=True, slots=True)
class ObservedInvocation:
    argv: tuple[str, ...]
    frozen_selection: str
    record: RecordBinding
    approval: RecordBinding


_HEX = frozenset("0123456789abcdef")
_TAIL = ("--admission-record", Slot.RECORD, "--admission-sha256", Slot.RECORD_PIN,
         "--prep-approval", Slot.APPROVAL, "--prep-approval-sha256", Slot.APPROVAL_PIN)


def _pin(value):
    return type(value) is str and len(value) == 64 and all(c in _HEX for c in value)


def _path(value):
    # Lexical model only: this does not establish any real path's identity.
    return (type(value) is str and 2 <= len(value) <= 512 and value.startswith("/")
            and value.isprintable() and "\\" not in value
            and all(piece not in ("", ".", "..") for piece in value[1:].split("/")))


def _digest(domain, fields):
    return sha256(json.dumps([domain, *fields], ensure_ascii=True,
                             separators=(",", ":")).encode("ascii")).hexdigest()


def template_digest(template):
    if type(template) is not Template or type(template.argv) is not tuple or len(template.argv) != 13:
        return None
    argv = template.argv
    if (not _path(argv[0]) or not _path(argv[4]) or argv[0] == argv[4]
            or not _pin(template.interpreter_identity) or not _pin(template.entry_identity)
            or template.interpreter_identity == template.entry_identity):
        return None
    expected_literals = ("-I", "-S", "-B")
    if any(type(a) is not str or a != b for a, b in zip(argv[1:4], expected_literals)):
        return None
    if any((a is not b) if type(b) is Slot else (type(a) is not str or a != b)
           for a, b in zip(argv[5:], _TAIL)):
        return None
    tokens = [["slot", token.value] if type(token) is Slot else ["literal", token] for token in argv]
    return _digest("og.inert-prep.producer-template/v1",
                   [tokens, template.interpreter_identity, template.entry_identity])


def measurement_digest(measurement):
    if type(measurement) is not Measurement:
        return None
    fields = (measurement.template_pin, measurement.admission, measurement.scope,
              measurement.issuer, measurement.frozen_selection)
    return _digest("og.inert-prep.measurement/v1", fields) if all(_pin(v) for v in fields) else None


def approval_digest(approval):
    if type(approval) is not Approval:
        return None
    fields = (approval.template_pin, approval.measurement_pin, approval.admission,
              approval.scope, approval.issuer, approval.effect_scope)
    return _digest("og.inert-prep.approval/v1", fields) if all(_pin(v) for v in fields) else None


def _binding(value):
    return (type(value) is RecordBinding and _path(value.locator)
            and all(_pin(v) for v in (value.object_identity, value.custody_identity, value.content_pin)))


def resolve_argv(template, measurement, approval, enrolled, observed):
    """Return a matching synthetic argv tuple, or None. Invoke nothing.

    Enrolled identities and observed bindings are independently supplied
    stand-ins. This does not authenticate them or prove a real measurement,
    custody continuity, or permission. Neither measured nor approved content
    can pin a final vector that embeds that content's own digest.
    """
    if type(enrolled) is not Enrolled or type(observed) is not ObservedInvocation:
        return None
    anchor_fields = (enrolled.template_pin, enrolled.measurement_pin, enrolled.approval_pin,
                     enrolled.admission, enrolled.scope, enrolled.measurer, enrolled.approver,
                     enrolled.frozen_selection, enrolled.effect_scope)
    if (not all(_pin(v) for v in anchor_fields) or enrolled.measurer == enrolled.approver
            or not all(_binding(v) for v in (enrolled.record, enrolled.approval, observed.record, observed.approval))):
        return None
    if (template_digest(template), measurement_digest(measurement), approval_digest(approval)) != (
            enrolled.template_pin, enrolled.measurement_pin, enrolled.approval_pin):
        return None
    if ((measurement.template_pin, measurement.admission, measurement.scope,
         measurement.issuer, measurement.frozen_selection) != (
            enrolled.template_pin, enrolled.admission, enrolled.scope, enrolled.measurer, enrolled.frozen_selection)
            or (approval.template_pin, approval.measurement_pin, approval.admission, approval.scope,
                approval.issuer, approval.effect_scope) != (
                enrolled.template_pin, enrolled.measurement_pin, enrolled.admission, enrolled.scope,
                enrolled.approver, enrolled.effect_scope)):
        return None
    record, approved = enrolled.record, enrolled.approval
    argv = template.argv
    if (len({argv[0], argv[4], record.locator, approved.locator}) != 4
            or len({template.interpreter_identity, template.entry_identity,
                    record.object_identity, approved.object_identity}) != 4
            or record.content_pin != enrolled.measurement_pin or approved.content_pin != enrolled.approval_pin
            or observed.record != record or observed.approval != approved
            or not _pin(observed.frozen_selection) or observed.frozen_selection != enrolled.frozen_selection):
        return None

    bindings = {Slot.RECORD: record.locator, Slot.RECORD_PIN: enrolled.measurement_pin,
                Slot.APPROVAL: approved.locator, Slot.APPROVAL_PIN: enrolled.approval_pin}
    resolved = tuple(bindings[token] if type(token) is Slot else token for token in argv)
    if (type(observed.argv) is not tuple or len(observed.argv) != len(resolved)
            or any(type(value) is not str or value != wanted for value, wanted in zip(observed.argv, resolved))):
        return None
    return resolved

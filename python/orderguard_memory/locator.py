"""Byte-exact pointers into a single pinned UTF-8 source revision.

A locator demonstrates where words came from, not whether they are true or
authorized. The caller must authorize and load the source in the right account.
"""
from dataclasses import dataclass
from hashlib import sha256


class LocatorError(ValueError):
    """The expected exact source span cannot be proven."""


def _span(raw: bytes, start: int, end: int) -> str:
    if type(start) is not int or type(end) is not int or not 0 <= start < end <= len(raw):
        raise LocatorError("invalid UTF-8 byte range")
    try:
        return raw[start:end].decode("utf-8")
    except UnicodeDecodeError as exc:
        raise LocatorError("span splits a UTF-8 character") from exc


@dataclass(frozen=True, slots=True)
class SourceSpan:
    source_id: str
    field: str
    revision_sha256: str
    start_byte: int
    end_byte: int

    @classmethod
    def pin(cls, source_id: str, field: str, text: str, start: int, end: int) -> "SourceSpan":
        if not source_id or not field:
            raise LocatorError("source and field are required")
        raw = text.encode("utf-8")
        _span(raw, start, end)
        return cls(source_id, field, sha256(raw).hexdigest(), start, end)

    def resolve(self, source_id: str, field: str, text: str) -> str:
        if (source_id, field) != (self.source_id, self.field):
            raise LocatorError("source occurrence or field does not match")
        raw = text.encode("utf-8")
        if sha256(raw).hexdigest() != self.revision_sha256:
            raise LocatorError("source bytes changed; refusing to retarget")
        return _span(raw, self.start_byte, self.end_byte)

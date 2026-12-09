"""Synthetic scenario and hand-written byte/order oracles. No candidate imports."""
SCOPE = {"tenant": "demo", "book": "A", "role": "review"}
# These are independent occurrences even though two exact quotes have equal bytes.
INITIAL = (
    ("owner", "1", b"cap=80\r\n", "cap", 4, 6),
    ("report", "1", b"exp=80\n", "exp", 4, 6),
    ("note", "1", "d=九月\n".encode(), "day", 2, 8),
)
AMEND = ("note", "2", "d=十月\n".encode(), "day", 2, 8)
FIELDS = ("cap", "exp", "day")
EXPECTED_IDS_OLD = ("owner@1:4-6", "report@1:4-6", "note@1:2-8")
EXPECTED_IDS_NEW = ("owner@1:4-6", "report@1:4-6", "note@2:2-8")
# Deliberately NOT generated with bridge code. Tabs, CRLF and trailing newline
# are part of the wire protocol. Context changes across compaction, not evidence.
FRESH = "OG/SYNTHETIC-1\r\ncontext=full history available\r\ncut=6\r\ncap\towner@1:4-6\t80\r\nexp\treport@1:4-6\t80\r\nday\tnote@1:2-8\t九月\r\n".encode()
COMPACT = "OG/SYNTHETIC-1\r\ncontext=lossy summary: limit may be 90\r\ncut=6\r\ncap\towner@1:4-6\t80\r\nexp\treport@1:4-6\t80\r\nday\tnote@1:2-8\t九月\r\n".encode()
CURRENT = "OG/SYNTHETIC-1\r\ncontext=lossy summary: limit may be 90\r\ncut=8\r\ncap\towner@1:4-6\t80\r\nexp\treport@1:4-6\t80\r\nday\tnote@2:2-8\t十月\r\n".encode()

"""Separate fixed synthetic entrypoints; only a vetted public transcript may leave."""

from hashlib import sha256
import os
from pathlib import Path
from selectors import DefaultSelector, EVENT_READ
from shutil import which
from stat import S_ISREG
from subprocess import DEVNULL, PIPE, Popen
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from .pins import PRIVATE_FILES, PUBLIC_FILES


NEUTRAL = b"OrderGuard | Synthetic operator result unavailable.\n"
_PRIVATE_OUTPUT = (
    b"OrderGuard | Synthetic private evidence handoff\n"
    b"Nominal fixture: both records reopened after mock scratch removal.\n"
    b"Transport-only fixture: both records reopened after mock scratch removal.\n"
    b"Changed stdout and changed teardown: withheld.\n"
    b"Not a real custody, cleanup, review, or release verdict.\n"
)
_PUBLIC_SHA256 = "04adb2c7e3ef3ee6e800e092809965dd83fadf25363c78c5321781bdba54e489"
_PUBLIC_SIZE = 656
_PUBLIC_SCRIPT = "research/offline_operator_read_only_journey/demo.mjs"
_BOOTSTRAP = (
    "import runpy,sys; sys.path.insert(0,'.'); "
    "runpy.run_module('research.offline_operator_private_evidence_journey',run_name='__main__')"
)
_SOURCE_LIMIT = 128 * 1024
_STREAM_LIMIT = 4096
_ATTEMPT_LIMIT = 4.0


class Unavailable(Exception):
    pass


def _stage(source, destination, pins):
    """Copy only hash-verified bytes, never launch against the source checkout."""
    for name, digest in pins:
        offered = source / name
        # Opening nonblocking and with no final symlink prevents a substituted
        # FIFO from blocking between the type and digest checks.
        descriptor = os.open(offered, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, "rb") as stream:
            if not S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise Unavailable
            raw = stream.read(_SOURCE_LIMIT + 1)
        if len(raw) > _SOURCE_LIMIT or sha256(raw).hexdigest() != digest:
            raise Unavailable
        pinned = destination / name
        pinned.parent.mkdir(parents=True, exist_ok=True)
        pinned.write_bytes(raw)


def _invoke(command, root, deadline):
    """Run one pinned inert program; return no bytes on timeout, stderr, or failure."""
    if deadline <= monotonic():
        raise Unavailable
    child = Popen(command, cwd=root, stdin=DEVNULL, stdout=PIPE, stderr=PIPE,
                  env={"LANG": "C", "LC_ALL": "C", "TMPDIR": str(root)})
    stdout = bytearray()
    try:
        with DefaultSelector() as selector:
            selector.register(child.stdout, EVENT_READ)
            selector.register(child.stderr, EVENT_READ)
            while selector.get_map():
                remaining = deadline - monotonic()
                if remaining <= 0:
                    raise Unavailable
                for ready, _ in selector.select(remaining):
                    stream = ready.fileobj
                    chunk = os.read(stream.fileno(), _STREAM_LIMIT)
                    if not chunk:
                        selector.unregister(stream)
                    elif stream is child.stderr or len(stdout) + len(chunk) > _STREAM_LIMIT:
                        raise Unavailable
                    else:
                        stdout.extend(chunk)
        remaining = deadline - monotonic()
        if remaining <= 0 or child.wait(timeout=remaining) != 0:
            raise Unavailable
        return bytes(stdout)
    finally:
        try:
            if child.poll() is None:
                child.kill()
                child.wait(timeout=0.5)
        finally:
            child.stdout.close()
            child.stderr.close()


def run(public_source):
    """Produce public bytes or the one neutral response, never private bytes."""
    try:
        node = which("node")
        if node is None:
            raise Unavailable
        private_source = Path(__file__).resolve().parents[2]
        with TemporaryDirectory(prefix="og-fixed-synthetic-boundary-") as directory:
            root = Path(directory)
            public = root / "public"
            private = root / "private"
            _stage(private_source, private, PRIVATE_FILES)
            _stage(Path(public_source), public, PUBLIC_FILES)
            deadline = monotonic() + _ATTEMPT_LIMIT
            private_stdout = _invoke([sys.executable, "-I", "-S", "-B", "-c", _BOOTSTRAP],
                                     private, deadline)
            if private_stdout != _PRIVATE_OUTPUT:
                raise Unavailable
            public_stdout = _invoke([str(Path(node).resolve()), _PUBLIC_SCRIPT], public, deadline)
            if len(public_stdout) != _PUBLIC_SIZE or sha256(public_stdout).hexdigest() != _PUBLIC_SHA256:
                raise Unavailable
        return public_stdout
    except Exception:
        # Nothing from either process, any paths, or exception diagnostics is reflected.
        return NEUTRAL

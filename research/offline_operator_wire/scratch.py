"""Trusted-parent explicit scratch binding, not a host authorization or sandbox."""
from dataclasses import dataclass
import os
from pathlib import Path
import stat
import tempfile

from .boundary import BoundaryFailure


def require(condition):
    if not condition:
        raise BoundaryFailure("CASE_SCRATCH_UNVERIFIED")


def named_temp_parents():
    """Known ambient paths for exclusion only; never probe the ambient allocator."""
    settings = (tempfile.tempdir, *(os.environ.get(key) for key in ("TMPDIR", "TEMP", "TMP")),
                "/tmp", "/var/tmp", "/usr/tmp", os.getcwd())
    return tuple(Path(os.fsdecode(name)).resolve() for name in settings if name)


def fixture_temp_parents():
    # Keep the physical /tmp root and first usable ambient root check without
    # tempfile.gettempdir()'s potential probe write. Neither is a scratch choice.
    parents = {Path("/tmp").resolve()}
    for path in named_temp_parents():
        if path.is_dir() and os.access(path, os.W_OK | os.X_OK):
            parents.add(path)
            break
    return parents


def identity(path):
    node = path.lstat()
    return node.st_dev, node.st_ino


def check_private_path(path):
    require(isinstance(path, Path) and path.is_absolute() and path == path.resolve(strict=True))
    entry = path.lstat()
    require(stat.S_ISDIR(entry.st_mode) and entry.st_uid == os.geteuid()
            and stat.S_IMODE(entry.st_mode) == 0o700)
    actual = entry.st_dev, entry.st_ino
    for node in named_temp_parents():
        require(not node.is_relative_to(path))
        for parent in (node, *node.parents):
            try:
                require(identity(parent) != actual)
            except FileNotFoundError:
                pass
    return actual


@dataclass(frozen=True)
class CaseScratch:
    path: Path
    device: int
    inode: int

    def checked(self):
        require(type(self.device) is int and self.device >= 0
                and type(self.inode) is int and self.inode > 0)
        require(check_private_path(self.path) == (self.device, self.inode))
        return self.path


def bind(path, device, inode, protected):
    """Fail closed on overlapping paths or physical role ancestors, at preflight."""
    approval = CaseScratch(path, device, inode)
    base = approval.checked()
    base_ancestors = {identity(parent) for parent in base.parents}
    for role in protected:
        role = role.resolve(strict=True)
        require(not base.is_relative_to(role) and not role.is_relative_to(base)
                and identity(role) not in base_ancestors
                and all(identity(node) != (device, inode) for node in (role, *role.parents)))
    require(not any(base.iterdir()))
    return approval


def launcher_dir(binding):
    return tempfile.TemporaryDirectory(prefix="og-single-review-", dir=binding.checked())


def scoped_call(binding, transport, *args):
    return transport(*args, scratch_base=binding.checked())

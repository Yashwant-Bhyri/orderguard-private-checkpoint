"""Test-only observation of the stock publisher; never installed by an operator."""
from pathlib import Path
import json
import os
import stat
import sys

from ..memory_publication import publisher as native

def main():
    mode, channel, *args = sys.argv[1:]
    trace_fd = int(channel)
    ptr = Path(args[args.index("--publication")+1])
    def trace(event):
        os.write(trace_fd, (json.dumps(event,sort_keys=True)+"\n").encode())
    def same(stat_result,path):
        try:
            observed=path.stat()
        except FileNotFoundError:
            return False
        return (stat_result.st_dev,stat_result.st_ino)==(observed.st_dev,observed.st_ino)

    real_fsync = os.fsync
    def measured_fsync(fd):
        f=os.fstat(fd)
        if stat.S_ISDIR(f.st_mode) and same(f,ptr.parent):
            role="publication_directory"
        elif stat.S_ISREG(f.st_mode) and same(f,ptr):
            role="current_pointer"
        elif stat.S_ISREG(f.st_mode):
            role="other_regular_file"
        else:
            role="other"
        real_fsync(fd)
        trace({"completed_fsync":role})
    # Real syscall returns first; note only the matching type/identity, not paths.
    os.fsync=measured_fsync
    real_replace=os.replace
    def observed_replace(src,dst,*args,**kwargs):
        trace({"pointer_replace_enter":Path(dst)==ptr})
        return real_replace(src,dst,*args,**kwargs)
    os.replace=observed_replace
    if mode=="pause":
        def stop_before_sync(directory):
            if Path(directory)!=ptr.parent: raise ValueError("wrong directory")
            trace({"barrier":"post_replace_pre_directory_sync"})
            # There is no successful resume command. Parent only terminates
            # this disposable synthetic publisher after independently reading.
            os.read(0,1)
            raise RuntimeError("barrier released unexpectedly")
        native._sync_directory=stop_before_sync
    elif mode!="trace":
        raise ValueError("unknown test mode")
    return native.main(args)
if __name__=="__main__":
    raise SystemExit(main())

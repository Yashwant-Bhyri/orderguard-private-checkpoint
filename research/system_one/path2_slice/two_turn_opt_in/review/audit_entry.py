"""Run the real research CLI with Python open auditing; independent test only."""
import json
import os
from pathlib import Path
import runpy
import sys

if __name__ == "__main__":
    cli = Path(sys.argv[1]).resolve()
    target = Path(os.environ["P2_AUDIT_FILE"]).resolve()

    # Open the audit destination before installing hook, to avoid recursion.
    with target.open("w", encoding="utf-8") as audit:
        def record(event, args):
            if event != "open" or not isinstance(args[0], (str, bytes)):
                return
            path = os.path.abspath(os.fsdecode(args[0]))
            if not path.startswith(str(cli.parent) + os.sep):
                return
            audit.write(json.dumps([path, args[1], args[2]]) + "\n")
            audit.flush()

        sys.addaudithook(record)
        sys.argv = [str(cli), *sys.argv[2:]]
        sys.path.insert(0, str(cli.parent))
        runpy.run_path(str(cli), run_name="__main__")

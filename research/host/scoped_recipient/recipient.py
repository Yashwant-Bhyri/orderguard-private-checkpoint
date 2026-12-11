"""A separate local fixture consumer. Reads one bounded quote, no host transcript."""
import hashlib
import json
from pathlib import Path
import re
import sys

raw=sys.stdin.buffer.read(513)
if len(raw)>512:
    raise SystemExit(2)
text=raw.decode("utf-8")
match=re.fullmatch(r"北 archive (?:counted |corrected the count to )([0-9]+) cartons\.",text)
if not match:
    raise SystemExit(2)
result={"id":sys.argv[2],"digest":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"count":int(match[1])}
# Only the recipient creates this per-request witness; refuse to replace an earlier acknowledgment.
with Path(sys.argv[1]).open("x") as f:
    json.dump(result,f)
print(json.dumps(result))

"""Receiver process: store exactly the binary stream observed on stdin; no rendering."""
from pathlib import Path
import sys

with Path(sys.argv[1]).open("xb") as file:
    file.write(sys.stdin.buffer.read())

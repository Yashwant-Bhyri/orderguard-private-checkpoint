"""Command only for the four fixed synthetic vectors."""
import sys

from .journey import NEUTRAL, exercise

result = exercise(sys.argv[1] if len(sys.argv) == 2 else "")
sys.stdout.buffer.write(result.stdout)
raise SystemExit(2 if result.stdout == NEUTRAL else 0)

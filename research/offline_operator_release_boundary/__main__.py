import sys

from .entry import NEUTRAL, run


def main():
    result = run(sys.argv[1]) if len(sys.argv) == 2 else NEUTRAL
    sys.stdout.buffer.write(result)
    return 1 if result == NEUTRAL else 0


if __name__ == "__main__":
    raise SystemExit(main())

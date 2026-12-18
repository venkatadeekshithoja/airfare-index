"""Command-line entry point.

    python run.py collect   # fetch today's quotes into data/airfare.db
    python run.py build     # clean, compute index, test hypotheses, render outputs
    python run.py all       # collect then build
"""

import sys


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else "all"
    if command not in {"collect", "build", "all"}:
        print(__doc__)
        return 2

    if command in {"collect", "all"}:
        from airfare.collect import collect

        print("Collecting quotes...")
        print(collect())

    if command in {"build", "all"}:
        from airfare.pipeline import build

        build()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

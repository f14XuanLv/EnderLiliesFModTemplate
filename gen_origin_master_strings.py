from __future__ import annotations

import argparse
from pathlib import Path

from MasterStringsAnalyzer.analyze_master_strings import generate_master_strings


PROJECT_DIR = Path(__file__).resolve().parent
ORIGIN_MASTER_STRINGS = PROJECT_DIR / "origin_master_strings.tsv"


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate origin_master_strings.tsv from the original Master.strings.bank.")
    parser.add_argument("origin_bank", type=Path, help="Path to the original Master.strings.bank file.")
    args = parser.parse_args()

    out_path = generate_master_strings(args.origin_bank, ORIGIN_MASTER_STRINGS)
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

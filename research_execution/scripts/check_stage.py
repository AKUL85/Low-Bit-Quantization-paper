"""Show the execution disposition for an experiment stage."""
import argparse
import json
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    stages = json.loads((root / "configs/stages.json").read_text())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    print(json.dumps(stages[args.stage], indent=2))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

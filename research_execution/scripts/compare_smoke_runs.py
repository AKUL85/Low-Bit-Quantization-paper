"""Check two independently completed development runs for exact scored-evidence parity."""
import argparse
from pathlib import Path

import numpy as np

from src.artifacts import read_json, verify_run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    args = parser.parse_args()
    if args.first.resolve() == args.second.resolve():
        parser.error("provide distinct runs")
    for run in (args.first, args.second):
        verify_run(run)
    if read_json(args.first / "run.json") != read_json(args.second / "run.json"):
        raise ValueError("Run configurations, source hashes or runtimes differ")
    for name in ("dataset.json", "splits.json", "results/processed/metrics.json", "results/processed/quantization.json"):
        if read_json(args.first / name) != read_json(args.second / name):
            raise ValueError(f"Different {name}")
    with np.load(args.first / "results/raw/synthetic.npz", allow_pickle=False) as a:
        with np.load(args.second / "results/raw/synthetic.npz", allow_pickle=False) as b:
            if set(a.files) != set(b.files):
                raise ValueError("Different array keys")
            for key in a.files:
                if not np.array_equal(a[key], b[key]):
                    raise ValueError(f"Arrays differ: {key}")
            print(f"Verified exact parity for {len(a.files)} arrays, metrics, quantizer metadata and splits.")


if __name__ == "__main__":
    main()

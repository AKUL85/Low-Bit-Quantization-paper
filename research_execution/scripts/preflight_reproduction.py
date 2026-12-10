"""Stage pinned historical sources and rerun the existing source fixtures on another host."""
import argparse
import importlib.metadata
from pathlib import Path
import shutil
import subprocess
import sys
import time
from urllib.request import urlopen

from src.artifacts import atomic_write, read_json, write_json
from src.data import sha256, verify_cifar100


ROOT = Path(__file__).resolve().parents[1]
HISTORICAL = ROOT / "reproduction"


def source_url(relative, config):
    if relative.startswith("source/priv-qdnn/"):
        name = relative.removeprefix("source/priv-qdnn/")
        repository = "JeffffffFu/Priv-QDNN"
        commit = config["P153"]["author_repo_commit"]
    elif relative.startswith("source/brecq/"):
        name = relative.removeprefix("source/brecq/")
        if name != "main_imagenet.py":
            name = "quant/" + name
        repository = "yhhhli/BRECQ"
        commit = config["P093"]["upstream_brecq_commit_for_fixture"]
    elif relative == "source/lira/plot.py":
        name = "research/mi_lira_2021/plot.py"
        repository = "tensorflow/privacy"
        commit = config["validation"]["lira_fixture_commit"]
    else:
        raise ValueError(f"Unmapped source: {relative}")
    return f"https://raw.githubusercontent.com/{repository}/{commit}/{name}"


def stage_pinned_files(output, cache, allow_fetch):
    config = read_json(HISTORICAL / "configurations.json")
    retrieved = {}
    for line in (HISTORICAL / "source-files.sha256").read_text().splitlines():
        expected, relative = line.split(maxsplit=1)
        url = source_url(relative, config)
        src = cache / relative
        dest = output / relative
        if src.is_file():
            if sha256(src) != expected:
                raise ValueError(f"Cached source digest mismatch: {relative}")
            atomic_write(dest, lambda stream: stream.write(src.read_bytes()))
            retrieved[relative] = {"origin": "provided cache", "sha256": expected, "pinned_url": url}
        elif allow_fetch:
            with urlopen(url, timeout=25) as response:
                payload = response.read()
            atomic_write(dest, lambda stream: stream.write(payload))
            retrieved[relative] = {"origin": "pinned URL", "sha256": expected, "pinned_url": url}
        else:
            raise FileNotFoundError(f"{relative} missing. Supply --source-cache or use --fetch-sources.")
        if sha256(dest) != expected:
            raise ValueError(f"Staged source digest mismatch: {relative}")
    write_json(output / "source-provenance.json", retrieved)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True, help="A new output directory.")
    parser.add_argument("--source-cache", type=Path, default=HISTORICAL)
    parser.add_argument("--fetch-sources", action="store_true", help="Fetch only pinned source files over HTTPS.")
    parser.add_argument("--cifar-archive", type=Path, help="Checksum-valid public CIFAR-100 Python archive.")
    args = parser.parse_args()
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=False)
    status = {"gate": "blocked", "research_completion": False}
    write_json(output / "status.json", {**status, "preflight": "running"})
    start = time.perf_counter()
    try:
        stage_pinned_files(output, args.source_cache.resolve(), args.fetch_sources)
        for file in ("configurations.json", "source-files.sha256", "validate_sources.py"):
            shutil.copy2(HISTORICAL / file, output / file)
        (output / "data").mkdir()
        if args.cifar_archive:
            write_json(output / "dataset-integrity.json", verify_cifar100(args.cifar_archive))
            # The historical fixture expects a real local filename. Copy for portability.
            shutil.copyfile(args.cifar_archive, output / "data/cifar-100-python.tar.gz")
        deps = {}
        for package in ("numpy", "scipy", "scikit-learn", "torch", "torchvision"):
            deps[package] = importlib.metadata.version(package)
        with (output / "stdout.log").open("w") as log:
            subprocess.run([sys.executable, "-B", "validate_sources.py"], cwd=output,
                           stdout=log, stderr=subprocess.STDOUT, check=True)
        fixture = read_json(output / "validation_results.json")
        errors = [name for name, value in fixture.items() if isinstance(value, dict) and value.get("status") == "fixture error"]
        if errors:
            raise RuntimeError(f"Unexpected fixture errors: {errors}")
        write_json(output / "status.json", {**status, "preflight": "recorded", "packages": deps,
                                          "seconds": time.perf_counter() - start,
                                          "historical_run": "not_started",
                                          "reason": "See P093/P153 reproduction failures and alignment gates."})
        print(read_json(output / "status.json"))
    except Exception as error:
        write_json(output / "status.json", {**status, "preflight": "failed", "reason": str(error)})
        raise


if __name__ == "__main__":
    main()

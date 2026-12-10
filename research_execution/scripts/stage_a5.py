"""Stage A.5 dataset checks, candidate manifests and bounded, untrained smoke."""
import argparse
import hashlib
import hashlib
import importlib.metadata
import os
from pathlib import Path
import platform
import random
import shutil
import time
from urllib.request import urlopen

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")

from filelock import FileLock
import numpy as np
import torch
from torch.utils.data import DataLoader, TensorDataset
import yaml

from scripts.run_smoke import configure_device, seed_everything
from src.artifacts import atomic_write, evidence_files, hashed, verify_run, write_json
from src.cifar import batches, inventory, PUBLISHER, RELEASES, verify_archive
from src.data import sha256
from src.partitions import plan_roles
from src.runtime import runtime_usage


ROOT = Path(__file__).resolve().parents[1]
FINAL_INFRA_STATES = ("smoke_validated", "partition_candidate", "blocked_duplicates", "environment_recorded")


def check_runtime(settings):
    device = configure_device(settings["device"], settings["threads"])
    packages = {
        name: importlib.metadata.version(name)
        for name in ("torch", "torchvision", "numpy", "filelock", "PyYAML")
    }
    from torchvision.models import resnet18
    info = {
        "platform": platform.platform(), "python": platform.python_version(),
        "packages": packages, "cuda_build": torch.version.cuda,
        "available_accelerators": [
            {"name": torch.cuda.get_device_name(i),
             "memory_bytes": torch.cuda.get_device_properties(i).total_memory,
             "capability": list(torch.cuda.get_device_capability(i))}
            for i in range(torch.cuda.device_count())
        ],
        "device": str(device), "settings": settings,
        "deterministic_algorithms": torch.are_deterministic_algorithms_enabled(),
    }
    return device, info, resnet18


def resolve_archive(args, config):
    configured = (ROOT / config["archives"][args.dataset]).resolve()
    explicit = args.archive.resolve() if args.archive else None
    if explicit is not None and not explicit.is_file():
        raise FileNotFoundError(f"Explicit archive is missing: {explicit}")
    if explicit is not None:
        path = explicit
    elif configured.is_file():
        path = configured
    else:
        previous = ROOT / "reproduction/data" / RELEASES[args.dataset]["archive"]
        path = previous if previous.is_file() else configured
    if not path.is_file():
        if not args.download:
            raise FileNotFoundError(f"{args.dataset} archive missing; supply --archive or explicitly use --download.")
        path.parent.mkdir(parents=True, exist_ok=True)
        with FileLock(str(path) + ".lock"):
            if not path.is_file():
                url = PUBLISHER + RELEASES[args.dataset]["archive"]

                def fetch(stream):
                    with urlopen(url, timeout=30) as response:
                        shutil.copyfileobj(response, stream)
                    stream.flush()
                    verify_archive(Path(stream.name), args.dataset)

                atomic_write(path, fetch)
    return path, verify_archive(path, args.dataset)


def prepare(output, path, dataset, config, identity):
    labels, audit = inventory(path, dataset)
    write_json(output / "duplicate-audit.json", audit)
    if audit["exact_duplicate_groups"]:
        return {"status": "blocked_duplicates", "research_completion": False,
                "exact_duplicate_groups": audit["exact_duplicate_groups"],
                "cross_split_groups": audit["cross_split_groups"]}
    if config["protocol"]["final_test"] != audit["official_records"]["test"]:
        raise ValueError("The final utility role must preserve all official test IDs.")
    roles, targets, candidates, keep = plan_roles(labels, config["protocol"], config["development"])
    write_json(output / "roles.json", {
        "run_hash": identity["run_hash"], "status": "candidate_requires_review",
        "record_id_format": f"{dataset}/<official_split>/<zero-padded-row-index>",
        "official_train_roles": {k: v.tolist() for k, v in roles.items()},
        "official_test_ids": list(range(config["protocol"]["final_test"])),
        "threshold_target_training_membership": False,
        "reference_candidate_ids": candidates.tolist(),
        "reference_class_counts": [
            np.bincount(labels[candidates[mask]], minlength=RELEASES[dataset]["classes"]).tolist()
            for mask in keep
        ],
    })
    private = output / "team-private"
    write_json(private / "target_membership.json", {
        seed: {k: v.tolist() for k, v in membership.items()} for seed, membership in targets.items()
    })
    atomic_write(private / "reference_schedule.npz", lambda stream: np.savez_compressed(
        stream, candidate_ids=candidates, keep=keep, in_counts=keep.sum(axis=0),
        out_counts=(~keep).sum(axis=0),
    ))
    return {"status": "partition_candidate", "research_completion": False}


def seed_worker(_):
    seed = torch.initial_seed() % (2 ** 32)
    np.random.seed(seed)
    random.seed(seed)


def smoke(output, path, dataset, settings, device, build_model):
    seed_everything(settings["smoke_seed"])
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats(device)
    # Load an official batch for a forward-only check, without issuing membership or role assignments.
    raw, labels = next(batches(path, dataset, "train"))
    n = min(len(labels), max(settings["batch_size"], 32))
    x = torch.from_numpy(raw[:n].copy()).reshape(n, 3, 32, 32)
    ids = torch.arange(n)
    data = TensorDataset(x, torch.from_numpy(labels[:n].copy()), ids)
    loader = DataLoader(data, batch_size=settings["batch_size"], num_workers=settings["workers"],
                        generator=torch.Generator().manual_seed(settings["smoke_seed"]),
                        worker_init_fn=seed_worker, pin_memory=device.type == "cuda")
    images, y, indices = next(iter(loader))
    kwargs = {"weights": None, "num_classes": RELEASES[dataset]["classes"]}
    model = build_model(**kwargs).to(device).eval()
    images = images.to(device, dtype=torch.float32, non_blocking=device.type == "cuda").div_(255)
    with torch.inference_mode():
        logits = model(images).cpu()
    if logits.shape != (len(y), kwargs["num_classes"]) or not torch.isfinite(logits).all():
        raise ValueError("Dataset/model smoke produced invalid logits.")
    checkpoint = output / "checkpoints/untrained-resnet18.pt"
    atomic_write(checkpoint, lambda stream: torch.save(model.state_dict(), stream))
    checksum = sha256(checkpoint)
    del model
    restored = build_model(**kwargs).to(device).eval()
    restored.load_state_dict(torch.load(checkpoint, weights_only=True, map_location=device), strict=True)
    with torch.inference_mode():
        torch.testing.assert_close(restored(images).cpu(), logits, atol=0, rtol=0)
    if sha256(checkpoint) != checksum:
        raise ValueError("Checkpoint hash changed during round-trip.")
    atomic_write(output / "results/raw/infrastructure-batch.npz", lambda stream: np.savez_compressed(
        stream, logits=logits.numpy(), predictions=logits.argmax(dim=1).numpy(),
        labels=y.numpy(), official_train_ids=indices.numpy(),
    ))
    write_json(output / "results/processed/validation.json", {
        "dataset": dataset, "examples": len(y), "checkpoint_sha256": checksum,
        "validation": {"finite_logits": True, "strict_checkpoint_roundtrip": True},
        "trained": False, "quantization": "not applicable", "membership_scores": "not applicable",
    })
    return {"status": "smoke_validated", "research_completion": False, "checkpoint_sha256": checksum}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("doctor", "prepare", "smoke", "verify"))
    parser.add_argument("--config", type=Path, default=ROOT / "EXPERIMENT_CONFIG.yaml")
    parser.add_argument("--dataset", choices=tuple(RELEASES))
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--output", type=Path, help="New writable output directory.")
    parser.add_argument("--run", type=Path, help="Existing result directory for verify.")
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"))
    parser.add_argument("--batch-size", type=int)
    parser.add_argument("--workers", type=int)
    args = parser.parse_args()
    if args.action == "verify":
        if not args.run:
            parser.error("--run is required for verify")
        print(verify_run(args.run, FINAL_INFRA_STATES))
        return 0
    if not args.output:
        parser.error("--output is required")
    if args.action != "doctor" and not args.dataset:
        parser.error("--dataset is required for prepare and smoke")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    status_path = output / "status.json"
    started = time.perf_counter()
    device = None
    status = {"status": "running", "research_completion": False}
    write_json(status_path, status)
    try:
        config_bytes = args.config.read_bytes()
        atomic_write(output / "EXPERIMENT_CONFIG.yaml", lambda stream: stream.write(config_bytes))
        config = yaml.safe_load(config_bytes)
        if config["stage"] != "A.5" or config["scientific_execution"] != "blocked":
            raise ValueError("This command accepts the A.5 infrastructure config only.")
        if config["protocol"]["duplicate_resolution"] != "require_team_decision":
            raise ValueError("No duplicate-removal policy is approved in Stage A.5.")
        settings = config["runtime"] | {
            name: value for name in ("device", "batch_size", "workers")
            if (value := getattr(args, name)) is not None
        }
        if settings["batch_size"] < 1 or settings["workers"] < 0 or settings["threads"] < 1:
            raise ValueError("Batch size and threads must be positive; workers must be nonnegative.")
        device, environment, build_model = check_runtime(settings)
        identity = {"action": args.action, "config": config, "runtime": environment,
                    "source_revision": os.environ.get("PTQ_SOURCE_REVISION"),
                    "config_file_sha256": hashlib.sha256(config_bytes).hexdigest(),
                    "source_sha256": {name: sha256(ROOT / name) for name in
                                      ("scripts/stage_a5.py", "src/cifar.py", "src/partitions.py", "src/runtime.py",
                                       "src/artifacts.py", "scripts/run_smoke.py")}}
        path = None
        if args.dataset:
            path, identity["archive"] = resolve_archive(args, config)
        identity["run_hash"] = hashed(identity)
        write_json(output / "run.json", identity)
        if args.action == "prepare":
            status = prepare(output, path, args.dataset, config, identity)
        elif args.action == "smoke":
            status = smoke(output, path, args.dataset, settings, device, build_model)
        else:
            status["status"] = "environment_recorded"
    except Exception as error:
        status = {"status": "failed", "research_completion": False,
                  "error_type": type(error).__name__, "error": str(error)}
        raise
    finally:
        write_json(output / "logs/infrastructure.json", {
            "seconds": time.perf_counter() - started, **(runtime_usage(device) if device else {}),
            "status": status["status"],
        })
        if status["status"] in FINAL_INFRA_STATES:
            manifest = output / "manifest.json"
            write_json(manifest, {"run_hash": identity["run_hash"], "sha256": {
                path.relative_to(output).as_posix(): sha256(path) for path in evidence_files(output)
            }})
            status["manifest_sha256"] = sha256(manifest)
        write_json(status_path, status)
    print(status)
    return 2 if status["status"] == "blocked_duplicates" else 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Execute and resume a synthetic end-to-end audit. No historical or CIFAR run is enabled."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import re
import time

# CUDA determinism requires this setting before the CUDA context is created.
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")

from filelock import FileLock
import numpy as np
import torch

from src.artifacts import atomic_write, evidence_files, hashed, read_json, verify_run, write_json
from src.attacks.scores import lira, log_confidence, log_odds, rmia_online
from src.data import fixture_data, sha256
from src.evaluation.metrics import counts, operating_point, transitions
from src.models.tiny import build_model, predict, train_epoch
from src.quantization.rtn import quantize_weights
from src.runtime import runtime_usage
from src.statistics.null import shuffled_group_check


ROOT = Path(__file__).resolve().parents[1]


def seed_everything(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def configure_device(requested, threads):
    if requested == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but is unavailable.")
    device = torch.device("cuda:0" if requested != "cpu" and torch.cuda.is_available() else "cpu")
    torch.set_num_threads(threads)
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.benchmark = False
    return device


def run_identity(config, device, threads, revision):
    source = {
        f.relative_to(ROOT).as_posix(): sha256(f)
        for f in sorted((ROOT / "src").rglob("*.py")) + [Path(__file__).resolve()]
    }
    environment = {
        "python": platform.python_version(), "numpy": np.__version__, "torch": str(torch.__version__),
        "cuda_build": torch.version.cuda, "device_type": device.type, "threads": threads,
        "accelerator": torch.cuda.get_device_name(device) if device.type == "cuda" else platform.machine(),
        "gpu_capability": list(torch.cuda.get_device_capability(device)) if device.type == "cuda" else None,
        "cpu_capability": torch.backends.cpu.get_cpu_capability() if device.type == "cpu" else None,
        "cudnn": torch.backends.cudnn.version() if device.type == "cuda" else None,
        "cublas_workspace": os.environ["CUBLAS_WORKSPACE_CONFIG"] if device.type == "cuda" else None,
    }
    identity = {"configuration": config, "source_sha256": source, "runtime": environment,
                "source_revision": revision}
    return {**identity, "run_hash": hashed(identity)}


def write_log(run, **entry):
    path = run / "logs" / "events.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as stream:
        stream.write(json.dumps({"time": datetime.now(timezone.utc).isoformat(), **entry}, allow_nan=False) + "\n")


def fit_models(run, config, identity, device, image_array, label_array, roles, epoch_budget):
    spec = config["model"]
    images = torch.from_numpy(image_array).to(device)
    labels = torch.from_numpy(label_array).to(device)
    model_roles = [("target", roles["target_keep"])] + [
        (f"reference-{i:03d}", mask) for i, mask in enumerate(roles["reference_keep"])
    ]
    remaining = epoch_budget
    models = []
    model_seed = config["seed"]
    for i, (name, mask) in enumerate(model_roles):
        seed_everything(model_seed + i)
        model = build_model(spec, config["dataset"]["classes"]).to(device)
        optimizer = torch.optim.SGD(model.parameters(), lr=spec["learning_rate"], momentum=0.9)
        checkpoint = run / "checkpoints" / f"{name}.pt"
        expected = {"run_hash": identity["run_hash"], "model": name, "mask_sha256": hashed(mask.tolist())}
        start_epoch = 0
        if checkpoint.exists():
            state = torch.load(checkpoint, map_location=device, weights_only=True)
            if state["identity"] != expected or not 0 <= state["epoch"] <= spec["epochs"]:
                raise ValueError(f"Checkpoint identity mismatch for {name}")
            model.load_state_dict(state["model"], strict=True)
            optimizer.load_state_dict(state["optimizer"])
            start_epoch = state["epoch"]
        indices = torch.from_numpy(np.flatnonzero(mask))
        for epoch in range(start_epoch, spec["epochs"]):
            if remaining == 0:
                return None
            start = time.perf_counter()
            epoch_seed = model_seed + 10000 * (i + 1) + epoch
            seed_everything(epoch_seed)
            loss = train_epoch(model, optimizer, images, labels, indices, spec["batch_size"], epoch_seed)
            if not np.isfinite(loss):
                raise ValueError(f"Nonfinite loss for {name}")
            atomic_write(checkpoint, lambda stream: torch.save({
                "identity": expected, "epoch": epoch + 1,
                "model": model.state_dict(), "optimizer": optimizer.state_dict(),
            }, stream))
            write_log(run, model=name, epoch=epoch + 1, seconds=time.perf_counter() - start, loss=loss)
            if remaining is not None:
                remaining -= 1
        models.append(model.eval().cpu())
    return models


def collect_predictions(models, images, config, device):
    widths = [32] + config["quantization"]["weights"]
    logits = {}
    quant_metadata = {}
    for bits in widths:
        model_logits = []
        for i, base in enumerate(models):
            model, metadata = quantize_weights(base, bits)
            values = predict(model.to(device), images, config["model"]["batch_size"])
            model_logits.append(values)
            quant_metadata[f"w{bits}/model-{i}"] = metadata
        logits[bits] = np.stack(model_logits)
    identity = predict(models[0].to(device), images, config["model"]["batch_size"])
    if not np.array_equal(identity, logits[32][0]):
        raise ValueError("FP identity check failed")
    return logits, quant_metadata


def evaluate(config, roles, logits, labels):
    audit = roles["audit_ids"]
    threshold = roles["threshold_ids"]
    utility = roles["utility_ids"]
    members = roles["target_keep"][audit]
    calibration_members = roles["threshold_fixture_labels"][threshold]
    candidate = np.concatenate([audit, threshold])
    keep = roles["reference_keep"][:, candidate]
    population = roles["rmia_population_ids"]
    rmia_ids = np.concatenate([candidate, population])
    queries = np.arange(len(candidate))
    groups = labels[audit]
    logp = {bits: np.stack([log_confidence(z, labels) for z in pool]) for bits, pool in logits.items()}
    odds = {bits: np.stack([log_odds(z, labels) for z in pool]) for bits, pool in logits.items()}
    arrays = {"labels": labels, "groups": groups, **roles}
    metrics = {"utility_accuracy": {}, "conditions": {}, "paired_transitions": {}}
    decisions = {}

    for bits, pooled_logits in logits.items():
        arrays[f"logits_w{bits}"] = pooled_logits
        arrays[f"predictions_w{bits}"] = pooled_logits.argmax(axis=-1)
        metrics["utility_accuracy"][f"w{bits}"] = float(np.mean(pooled_logits[0, utility].argmax(-1) == labels[utility]))
        for mode in config["audit"]["modes"]:
            for reference_bits in dict.fromkeys((32, bits) if mode != "loss" else (32,)):
                key = f"{mode}/w{bits}/ref_w{reference_bits}"
                if mode == "loss":
                    scores = logp[bits][0, candidate]
                elif mode.startswith("lira-"):
                    scores = lira(odds[bits][0, candidate], odds[reference_bits][1:][:, candidate],
                                  keep, mode == "lira-online", config["audit"]["variance_floor"])
                elif mode == "rmia":
                    scores = rmia_online(
                        logp[bits][0, rmia_ids], logp[reference_bits][1:][:, rmia_ids],
                        roles["reference_keep"][:, rmia_ids], queries,
                        np.arange(len(candidate), len(rmia_ids)), config["audit"]["rmia_gamma"],
                    )
                else:
                    raise ValueError(f"Unknown score mode: {mode}")
                if not np.isfinite(scores).all():
                    raise ValueError(f"Nonfinite score in {key}")
                store = key.replace("/", "__")
                arrays[f"scores__{store}"] = scores
                metrics["conditions"][key] = {}
                for fpr in config["audit"]["fprs"]:
                    cut = operating_point(scores[len(audit):], calibration_members, fpr)
                    predicted = scores[:len(audit)] > cut
                    calibration = counts(scores[len(audit):] > cut, calibration_members)
                    if calibration["fpr"] > fpr:
                        raise ValueError("Calibration FPR exceeded nominal cap")
                    metrics["conditions"][key][str(fpr)] = {
                        "threshold": cut, "threshold_counts": calibration,
                        "audit_counts": counts(predicted, members),
                        "groups": {str(g): counts(predicted[groups == g], members[groups == g]) for g in np.unique(groups)},
                    }
                    decisions[(mode, bits, reference_bits, fpr)] = predicted
                    arrays[f"decisions__{store}__{fpr}"] = predicted

    for (mode, bits, reference_bits, fpr), decision in decisions.items():
        if bits != 32:
            base = decisions[(mode, 32, 32, fpr)]
            metrics["paired_transitions"][f"{mode}/w{bits}/ref_w{reference_bits}/{fpr}"] = {
                "members": transitions(base, decision, members),
                "nonmembers": transitions(base, decision, ~members),
            }
    metrics["null_check"] = shuffled_group_check(members, groups, config["seed"], config["audit"]["permutations"])
    return arrays, metrics


def run_smoke(args):
    config = read_json(args.config)
    if config["stage"] != "synthetic-smoke" or config["quantization"]["method"] != "symmetric-per-output-channel-rtn-simulation":
        raise ValueError("This runner accepts the development synthetic-smoke stage only.")
    if config["quantization"]["activations"] != 32 or config["quantization"]["head"] != "quantized":
        raise ValueError("Fixture quantization requires A32 and the declared quantized head.")
    device = configure_device(args.device, args.threads)
    identity = run_identity(config, device, args.threads, args.source_revision)
    run = Path(args.output_root).resolve() / args.run_id
    run.mkdir(parents=True, exist_ok=True)
    with FileLock(str(run / ".run.lock"), timeout=0):
        identity_file = run / "run.json"
        if identity_file.exists() and read_json(identity_file) != identity:
            raise ValueError("Existing run uses a different config, source or environment. Use its exact runtime or a new run ID.")
        status_file = run / "status.json"
        if status_file.exists() and read_json(status_file)["status"] == "smoke_validated":
            print(verify_run(run))
            return
        write_json(identity_file, identity)
        status = {"status": "running", "research_completion": False}
        write_json(status_file, status)
        try:
            images, labels, roles = fixture_data(config["dataset"], config["seed"], config["references"]["count"])
            write_json(run / "splits.json", {key: value.tolist() for key, value in roles.items()})
            write_json(run / "dataset.json", {"kind": "synthetic", "shape": list(images.shape),
                                             "images_sha256": hashlib.sha256(images.tobytes()).hexdigest(),
                                             "labels_sha256": hashlib.sha256(labels.tobytes()).hexdigest()})
            models = fit_models(run, config, identity, device, images, labels, roles, args.epoch_budget)
            if models is None:
                write_json(status_file, {**status, "status": "paused"})
                return
            start = time.perf_counter()
            logits, quant_metadata = collect_predictions(models, torch.from_numpy(images).to(device), config, device)
            arrays, metrics = evaluate(config, roles, logits, labels)
            atomic_write(run / "results/raw/synthetic.npz", lambda stream: np.savez_compressed(stream, **arrays))
            write_json(run / "results/processed/metrics.json", metrics)
            write_json(run / "results/processed/quantization.json", quant_metadata)
            write_log(run, stage="synthetic-scoring", seconds=time.perf_counter() - start, **runtime_usage(device))
            manifest = {"run_hash": identity["run_hash"],
                        "sha256": {path.relative_to(run).as_posix(): sha256(path) for path in evidence_files(run)}}
            write_json(run / "manifest.json", manifest)
            write_json(status_file, {"status": "smoke_validated", "research_completion": False,
                                     "review": "pending", "manifest_sha256": sha256(run / "manifest.json")})
            print(verify_run(run))
        except Exception as error:
            write_json(status_file, {**status, "status": "failed", "reason": str(error)})
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "configs/smoke.json")
    parser.add_argument("--output-root", type=Path, default=ROOT / "results/runs")
    parser.add_argument("--run-id", default="synthetic-smoke")
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--source-revision", default=os.environ.get("PTQ_SOURCE_REVISION"),
                        help="Git revision of the transferred code snapshot, if supplied.")
    parser.add_argument("--epoch-budget", type=int, help="Pause cleanly after this many newly completed epochs.")
    parser.add_argument("--verify", type=Path, help="Verify an existing finished run without training.")
    args = parser.parse_args()
    if args.verify:
        print(verify_run(args.verify))
        return
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", args.run_id):
        parser.error("invalid run ID")
    if args.threads < 1 or (args.epoch_budget is not None and args.epoch_budget < 1):
        parser.error("threads and epoch budget must be positive")
    run_smoke(args)


if __name__ == "__main__":
    main()

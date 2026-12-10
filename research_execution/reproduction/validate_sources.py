"""Deterministic source fixtures for V1, plus bounded CPU capacity timing."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import sys
import tarfile
import tempfile
import time

import numpy as np
import scipy
from sklearn import metrics
from sklearn.model_selection import train_test_split
import torch
from torch import nn
from torch.utils.data import Subset
import torchvision

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "configurations.json").read_text())
VALIDATION = CONFIG["validation"]
PRIV = ROOT / "source" / "priv-qdnn"
BRECQ = ROOT / "source" / "brecq"


def digest(path, algorithm="sha256"):
    with path.open("rb") as source:
        return hashlib.file_digest(source, algorithm).hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_function(path, name, dependencies):
    """Load the pinned function without importing unrelated training backends."""
    tree = ast.parse(path.read_text())
    definition = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name)
    scope = dict(dependencies)
    exec(compile(ast.Module(body=[definition], type_ignores=[]), str(path), "exec"), scope)
    return scope[name]


def check_dataset():
    import pickle

    archive = ROOT / "data" / "cifar-100-python.tar.gz"
    if not archive.is_file():
        return {"status": "archive unavailable"}
    assert digest(archive, "md5") == VALIDATION["cifar100_python_md5"]
    results = {"status": "publisher MD5 and dataset structure verified", "sha256": digest(archive)}
    with tarfile.open(archive, "r:gz") as tar:
        for split, count, per_class in (("train", 50000, 500), ("test", 10000, 100)):
            member = tar.extractfile(f"cifar-100-python/{split}")
            assert member is not None
            raw = member.read()
            # Only parse the documented format after verifying the publisher checksum.
            payload = pickle.loads(raw, encoding="bytes")
            images = payload[b"data"]
            fine = np.asarray(payload[b"fine_labels"])
            coarse = np.asarray(payload[b"coarse_labels"])
            assert images.shape == (count, 3072) and images.dtype == np.uint8
            assert fine.min() == 0 and fine.max() == 99
            assert coarse.min() == 0 and coarse.max() == 19
            assert np.all(np.bincount(fine) == per_class)
            assert np.all(np.bincount(coarse) == per_class * 5)
            results[split] = {"examples": count, "examples_per_fine_class": per_class,
                              "member_sha256": hashlib.sha256(raw).hexdigest()}
    return results


def check_priv_indices():
    split = load_function(PRIV / "data/prepare_data.py", "split_dataset4",
                          {"torch": torch, "train_test_split": train_test_split})
    sample = load_function(PRIV / "training/utlis.py", "sample_target_samples",
                           {"torch": torch, "random": random, "Subset": Subset})
    seed = CONFIG["P153"]["example_split_seed"]
    target, shadow = split(list(range(50000)), seed)
    assert len(target) == len(shadow) == 25000
    assert set(target).isdisjoint(shadow) and set(target) | set(shadow) == set(range(50000))
    members = list(sample(target, 5000, seed))
    negatives = list(sample(list(range(10000)), 5000, seed))
    population = list(sample(shadow, 100, seed))
    calibration = list(sample(target, 4096, seed))
    assert len(set(members)) == len(set(negatives)) == 5000
    assert set(members) <= set(target) and set(population) <= set(shadow)
    assert len(set(calibration)) == 4096 and set(calibration) <= set(target)
    # Official train and test namespaces differ even when numeric row indices coincide.
    manifest = {
        "status": "released example index roles only",
        "seed": seed,
        "target_train": {"split": "official_train", "indices": target},
        "shadow_universe": {"split": "official_train", "indices": shadow},
        "population": {"split": "official_train", "indices": population},
        "target_calibration_requested": {"split": "official_train", "indices": calibration},
        "target_calibration_forwarded": {"split": "official_train", "indices": calibration[:2560]},
        "member_audit": {"split": "official_train", "membership": True, "indices": members},
        "nonmember_audit": {"split": "official_test", "membership": False, "indices": negatives}
    }
    path = ROOT / "data" / "P153-example-indices.json"
    path.write_text(json.dumps(manifest, separators=(",", ":")) + "\n")
    return {key: len(value["indices"]) for key, value in manifest.items() if isinstance(value, dict)} | {
        "sha256": digest(path), "seed": seed
    }


def check_brecq():
    layer = load_module("quant.quant_layer", BRECQ / "quant_layer.py")
    adaptive = load_module("bre_round_fixture", BRECQ / "adaptive_rounding.py")
    quantizer = layer.UniformAffineQuantizer(n_bits=4, symmetric=False, channel_wise=True)
    weights = torch.tensor([[-4., 11.], [-8., 22.]])
    quantizer(weights)
    torch.testing.assert_close(quantizer.delta, torch.tensor([[1.], [2.]]))
    torch.testing.assert_close(quantizer.zero_point, torch.tensor([[4.], [4.]]))
    probe = torch.tensor([[-6., -2.5, -1.5, 12.], [-16., -5., -3., 30.]])
    expected = torch.tensor([[-4., -2., -2., 11.], [-8., -4., -4., 22.]])
    torch.testing.assert_close(quantizer(probe), expected, atol=VALIDATION["fixture_atol"], rtol=0)
    learned = adaptive.AdaRoundQuantizer(quantizer, weights, round_mode="learned_hard_sigmoid")
    learned.alpha = nn.Parameter(torch.tensor([[1., -1.], [1., -1.]]))
    learned.soft_targets = False
    torch.testing.assert_close(learned(weights), torch.tensor([[-3., 11.], [-6., 22.]]))
    wrapped = layer.QuantModule(nn.Linear(2, 2), weight_quant_params={"n_bits": 4, "channel_wise": True})
    wrapped.set_quant_state(weight_quant=True, act_quant=False)
    assert wrapped.use_weight_quant and not wrapped.use_act_quant
    return {"status": "upstream affine and hard-rounding fixtures passed",
            "range": [0, 15], "scales": [1, 2], "zero_points": [4, 4],
            "clipped_rounded_outputs": expected.tolist(), "activation_quantized": False,
            "block_reconstruction": "not executed", "historical_stem_head_policy": "unresolved"}


def check_priv_quantizer():
    sys.path.insert(0, str(PRIV / "quantization/PTQ"))
    from PYT_PTQ import base_quant_modules, observer, quantizer, utils

    q = quantizer.AsymmetricQuantizer(4, observer.EMAMinMaxObserver(1, level="L"), ptq=True).eval()
    q(torch.tensor([-8., 7.]))
    torch.testing.assert_close(q.scale, torch.ones(1))
    torch.testing.assert_close(q.zero_point, torch.zeros(1))
    q.ptq = False
    output = q(torch.tensor([-16., -2.5, -1.5, 17.]))
    torch.testing.assert_close(output[1:3], torch.tensor([-2., -2.]))
    constant = quantizer.AsymmetricQuantizer(4, observer.EMAMinMaxObserver(1, level="L"), ptq=True).eval()
    nonfinite = not bool(torch.isfinite(constant(torch.ones(3))).all())
    wrapper = nn.Sequential(nn.Conv2d(3, 2, 3), nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(2, 2))
    source = PRIV / "quantization/PTQ/PYT_PTQ/PYT_PTQ.py"
    wrap = load_function(source, "inplace_quantize_layers", {"torch": torch, "quant": base_quant_modules})
    wrap(wrapper, 4, "cpu")
    for endpoint in (wrapper[0], wrapper[-1]):
        assert endpoint.weight_quantizer.bit == endpoint.input_quantizer.bit == 4
    fixture = nn.Sequential()
    batches = [(torch.zeros(1, 1), torch.zeros(1)) for _ in range(12)]
    seen = []
    hook = fixture.register_forward_hook(lambda *_: seen.append(1))
    utils.calibrate(fixture, batches, None)
    hook.remove()
    assert len(seen) == 10
    return {"status": "failed clipping and constant-tensor sanity" if nonfinite or output.min() < -8
            or output.max() > 7 else "passed",
            "declared_range": [-8, 7], "scale": q.scale.item(), "zero_point": q.zero_point.item(),
            "out_of_range_probe_output": output.tolist(), "constant_output_nonfinite": nonfinite,
            "first_conv_and_last_linear_bits": {"weights": 4, "inputs": 4},
            "calibration_batches_forwarded": len(seen)}


def check_metrics():
    path = PRIV / "attack/utils.py"
    nearest = load_function(path, "tpr_at_fpr", {"metrics": metrics, "np": np})
    labels = np.array([1, 1] + [0] * 200)
    scores = np.array([.95, .7] + [.8] * 3 + [.1] * 197)
    auc = metrics.roc_auc_score(labels, scores)
    assert auc > .5 and metrics.roc_auc_score(labels, -scores) < .5
    fpr, tpr, _ = metrics.roc_curve(labels, scores)
    nominal = .01
    index = np.argmin(np.abs(fpr - nominal))
    reported = nearest(labels, scores, nominal)
    assert reported == tpr[fpr == fpr[index]].max()
    assert fpr[index] > nominal

    lira = ROOT / "source/lira/plot.py"
    lira_score = load_function(lira, "generate_ours", {"np": np, "scipy": scipy})
    lira_roc = load_function(lira, "sweep", {"np": np, "roc_curve": metrics.roc_curve, "auc": metrics.auc})
    keep = np.array([[True, False], [True, False], [False, True], [False, True]])
    ref = np.where(keep, 3.0, -3.0)[:, :, None] + np.array([-.5, .5, -.5, .5])[:, None, None]
    polarity, answers = lira_score(keep, ref, [[True, False]], np.array([[[3.], [-3.]]]))
    lira_auc = lira_roc(np.array(polarity), answers)[2]
    assert polarity[0] < polarity[1] and lira_auc == 1

    class ProbabilityFixture:
        def __init__(self, values):
            self.values = values

        def predict_proba(self, x):
            p = self.values[x]
            return [[p, 1 - p]]

    rmia = load_function(PRIV / "attack/RMIA.py", "Score_RMIA", {"np": np})
    target = ProbabilityFixture([.85, .15])
    refs = [ProbabilityFixture([.4, .4])]
    rmia_scores = [rmia((i, 0), target, refs, [.5, 1., 2.], {"dataset_name": "cifar100"})
                   for i in range(2)]
    assert rmia_scores[0] > rmia_scores[1]
    return {"synthetic_auc": auc, "requested_fpr": nominal, "source_selected_fpr": fpr[index],
            "source_tpr": reported, "at_or_below_requested_fpr_tpr": tpr[fpr <= nominal].max(),
            "lira_source_lower_scores_are_members": polarity, "lira_synthetic_auc": lira_auc,
            "p153_rmia_source_higher_scores_are_members": rmia_scores}


def check_checkpoint_and_capacity():
    model_source = load_module("priv_rn_fixture", PRIV / "model/ResNet.py")
    model = model_source.resnet18(num_classes=100, in_channels=3)
    timing = VALIDATION["cpu_timing"]
    x = torch.randn(timing["batch"], 3, 32, 32)
    y = torch.arange(timing["batch"]) % 100
    model.eval()
    with torch.no_grad():
        expected = model(x[:1])
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "random-init-validation.pt"
        torch.save(model.state_dict(), path)
        checkpoint_sha = digest(path)
        reloaded = model_source.resnet18(num_classes=100, in_channels=3)
        reloaded.load_state_dict(torch.load(path, weights_only=True), strict=True)
        with torch.no_grad():
            torch.testing.assert_close(reloaded.eval()(x[:1]), expected, atol=0, rtol=0)
    del reloaded

    model.train()
    opt = torch.optim.Adam(model.parameters(), lr=.001)
    elapsed = []
    for i in range(timing["warmup_steps"] + timing["timed_steps"]):
        start = time.perf_counter()
        opt.zero_grad(set_to_none=True)
        nn.functional.cross_entropy(model(x), y).backward()
        opt.step()
        if i >= timing["warmup_steps"]:
            elapsed.append(time.perf_counter() - start)
    return {"checkpoint": "random-init strict round trip passed, no author checkpoint",
            "checkpoint_sha256": checkpoint_sha, "seconds_per_timed_step": elapsed,
            "synthetic_images_per_second": timing["batch"] * len(elapsed) / sum(elapsed)}


def main():
    seed = VALIDATION["seed"]
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(VALIDATION["threads"])
    torch.use_deterministic_algorithms(True)
    result = {"seed": seed, "python": sys.version, "torch": torch.__version__,
              "torchvision": torchvision.__version__, "cuda_build": torch.version.cuda,
              "cuda_available": torch.cuda.is_available()}
    for name, check in (("dataset", check_dataset), ("p153_example_indices", check_priv_indices),
                        ("p093_upstream_fixture", check_brecq), ("p153_quantizer", check_priv_quantizer),
                        ("metric_fixture", check_metrics), ("checkpoint_and_capacity", check_checkpoint_and_capacity)):
        start = time.perf_counter()
        try:
            result[name] = check()
        except Exception as error:
            result[name] = {"status": "fixture error", "error": f"{type(error).__name__}: {error}"}
        result[name]["wall_seconds"] = time.perf_counter() - start
    (ROOT / "validation_results.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()

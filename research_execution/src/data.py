import hashlib
from pathlib import Path
import tarfile

import numpy as np


CIFAR100_MEMBERS = {
    "train": "735e79b04f092ca3d2e6d07f368c0a7d70d48c48d28865950cc24454cf45129b",
    "test": "4b67687d9933c4db8f0831104447f15b93774f4f464bd0516f0f0f2ac83b7864",
}


def sha256(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_cifar100(path):
    with Path(path).open("rb") as stream:
        md5 = hashlib.file_digest(stream, "md5").hexdigest()
    if md5 != "eb9058c3a382ffc7106e4002c42a8d85":
        raise ValueError("CIFAR-100 archive MD5 mismatch")
    result = {"archive_sha256": sha256(path), "splits": {}}
    with tarfile.open(path, "r:gz") as archive:
        for name, expected in CIFAR100_MEMBERS.items():
            stream = archive.extractfile(f"cifar-100-python/{name}")
            if stream is None or hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"CIFAR-100 {name} member SHA-256 mismatch")
            result["splits"][name] = {"sha256": expected, "records": 50000 if name == "train" else 10000}
    return result


def fixture_data(spec, seed, references):
    if spec["name"] != "synthetic-images-v1":
        raise ValueError("Only the synthetic fixture is authorized by this runner.")
    n, t, population = spec["membership_universe"], spec["threshold"], spec["population"]
    stop = n + t + population
    total = stop + spec["utility_test"]
    if min(n, t, population) < 2 or stop % 2 or t % 2 or n % 2 or references < 4 or references % 2:
        raise ValueError("Fixture candidate pools must be positive and even, with at least four paired references.")
    rng = np.random.default_rng(seed)
    labels = np.arange(total, dtype=np.int64) % spec["classes"]
    images = rng.standard_normal((total, 3, spec["image_side"], spec["image_side"]), dtype=np.float32)
    images[np.arange(total), labels % 3, :2, :2] += 2
    target = np.zeros(total, dtype=bool)
    target[rng.permutation(n)[: n // 2]] = True
    threshold_member = np.zeros(total, dtype=bool)
    threshold_member[n + rng.permutation(t)[: t // 2]] = True
    mask = np.zeros((references, total), dtype=bool)
    for i in range(0, references, 2):
        mask[i, rng.permutation(stop)[: stop // 2]] = True
        mask[i + 1, :stop] = ~mask[i, :stop]
    if not np.all(mask[:, :stop].sum(axis=0) == references // 2):
        raise ValueError("Unbalanced reference inclusion")
    return images, labels, {
        "audit_ids": np.arange(n), "threshold_ids": np.arange(n, n + t),
        "rmia_population_ids": np.arange(n + t, stop),
        "utility_ids": np.arange(stop, total), "target_keep": target,
        "threshold_fixture_labels": threshold_member, "reference_keep": mask,
    }

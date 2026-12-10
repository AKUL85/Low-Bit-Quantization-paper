"""Verified CIFAR Python releases and exact-content checks, with original row IDs."""
from collections import defaultdict
import hashlib
import pickle
import tarfile

import numpy as np

from src.data import sha256


RELEASES = {
    "cifar10": {
        "archive": "cifar-10-python.tar.gz", "md5": "c58f30108f718f92721af3b95e74349a",
        "directory": "cifar-10-batches-py",
        "train": tuple(f"data_batch_{i}" for i in range(1, 6)), "test": ("test_batch",),
        "key": b"labels", "classes": 10,
    },
    "cifar100": {
        "archive": "cifar-100-python.tar.gz", "md5": "eb9058c3a382ffc7106e4002c42a8d85",
        "directory": "cifar-100-python", "train": ("train",), "test": ("test",),
        "key": b"fine_labels", "classes": 100,
    },
}
PUBLISHER = "https://cave.cs.toronto.edu/kriz/"


def verify_archive(path, dataset):
    release = RELEASES[dataset]
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "md5").hexdigest()
    if actual != release["md5"]:
        raise ValueError(f"{dataset} archive MD5 mismatch: {path.name}")
    return {"name": dataset, "release": release["archive"], "md5": actual,
            "sha256": sha256(path), "publisher_url": PUBLISHER + release["archive"]}


def batches(path, dataset, split):
    """Read a member from the already verified official pickle archive."""
    release = RELEASES[dataset]
    expected_batch = 50000 // len(release["train"]) if split == "train" else 10000
    with tarfile.open(path, "r:gz") as archive:
        for batch in release[split]:
            stream = archive.extractfile(f"{release['directory']}/{batch}")
            if stream is None:
                raise ValueError(f"Missing CIFAR member {batch}")
            data = pickle.loads(stream.read(), encoding="bytes")
            images = data[b"data"]
            labels = np.asarray(data[release["key"]], dtype=np.int64)
            if images.shape != (expected_batch, 3072) or images.dtype != np.uint8:
                raise ValueError(f"Unexpected image shape or dtype in {batch}")
            if labels.shape != (len(images),) or labels.min() < 0 or labels.max() >= release["classes"]:
                raise ValueError(f"Invalid class labels in {batch}")
            yield images, labels


def inventory(path, dataset):
    by_content = defaultdict(list)
    labels_by_split = {}
    for split in ("train", "test"):
        labels = []
        offset = 0
        for images, batch_labels in batches(path, dataset, split):
            for i, image in enumerate(images):
                by_content[hashlib.sha256(image).hexdigest()].append(
                    (split, offset + i, int(batch_labels[i]))
                )
            offset += len(images)
            labels.append(batch_labels)
        labels_by_split[split] = np.concatenate(labels)
    classes = RELEASES[dataset]["classes"]
    for split, total in (("train", 50000), ("test", 10000)):
        if not np.all(np.bincount(labels_by_split[split], minlength=classes) == total // classes):
            raise ValueError(f"Unexpected official CIFAR class counts in {split}")
    duplicates = [
        {"pixel_sha256": key,
         "records": [{"id": f"{dataset}/{split}/{i:05d}", "split": split, "index": i, "label": y}
                     for split, i, y in records],
         "crosses_official_splits": len({split for split, _, _ in records}) > 1,
         "conflicting_labels": len({y for _, _, y in records}) > 1}
        for key, records in by_content.items() if len(records) > 1
    ]
    audit = {"official_records": {key: len(value) for key, value in labels_by_split.items()},
             "exact_duplicate_groups": len(duplicates),
             "cross_split_groups": sum(group["crosses_official_splits"] for group in duplicates),
             "label_conflict_groups": sum(group["conflicting_labels"] for group in duplicates),
             "duplicate_groups": duplicates}
    return labels_by_split["train"], audit

import hashlib
import json
import os
from pathlib import Path
import tempfile

from src.data import sha256


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def hashed(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def atomic_write(path, writer):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".tmp-", delete=False) as stream:
        temporary = Path(stream.name)
        try:
            writer(stream)
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def write_json(path, value):
    atomic_write(path, lambda stream: stream.write(canonical(value) + b"\n"))


def read_json(path):
    return json.loads(Path(path).read_text())


def evidence_files(run):
    return sorted(
        path for path in run.rglob("*")
        if path.is_file() and not any(part.startswith(".") for part in path.relative_to(run).parts)
        and path.name not in {"manifest.json", "status.json"}
    )


def verify_run(run, allowed_statuses=("smoke_validated",)):
    run = Path(run)
    status = read_json(run / "status.json")
    if status["status"] not in allowed_statuses:
        raise ValueError(f"Run state is {status['status']}")
    manifest = read_json(run / "manifest.json")
    files = {path.relative_to(run).as_posix(): sha256(path) for path in evidence_files(run)}
    if files != manifest["sha256"] or status["manifest_sha256"] != sha256(run / "manifest.json"):
        raise ValueError("Evidence manifest mismatch")
    if manifest["run_hash"] != read_json(run / "run.json")["run_hash"]:
        raise ValueError("Run identity mismatch")
    return status

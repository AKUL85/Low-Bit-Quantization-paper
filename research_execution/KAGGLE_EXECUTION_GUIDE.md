# Kaggle execution guide

## Before the partner starts

1. Use the [execution checklist](reports/EXECUTION_CHECKLISTS.md) for the stage and confirm the approved configuration, code revision and input hashes.
2. Transfer the code snapshot using the [reproducibility guide](REPRODUCIBILITY_GUIDE.md). Upload an archive or extracted snapshot to a **private** Kaggle input, or use a private repository through the partner's authorized authentication. The partner performs uploads and saves. Keep credentials out of notebooks and outputs.
3. Import the relevant notebook from `notebooks/`. Use a CPU session for the first smoke and the historical preflight. For GPU smoke, enable GPU in notebook settings and set `PTQ_DEVICE=cuda` so GPU absence stops the run. Test CUDA with `torch.cuda.is_available()` in the notebook.
4. Use Kaggle's working directory, or another configured writable directory, for run outputs. Input mounts and saved versions are sources for copying a bundle back into the new session. Available accelerators, quota and saved output behavior depend on the partner's account and session. [Kaggle notebook documentation](https://www.kaggle.com/docs/notebooks)

## Notebook settings

In a setup cell before the notebook's configuration cell, set paths for the attached inputs. This example uses Kaggle platform defaults and placeholder input names.

```python
import os
os.environ["PTQ_PROJECT_ROOT"] = "/kaggle/input/your-code-snapshot/research_execution"
os.environ["PTQ_OUTPUT_ROOT"] = "/kaggle/working/ptq-runs"
os.environ["PTQ_SOURCE_REVISION"] = "<reviewed Git commit>"
os.environ["PTQ_DEVICE"] = "cuda"  # set to cpu for the first check
os.environ["PTQ_RUN_ID"] = "synthetic-notebook"
os.environ["PTQ_EPOCH_BUDGET"] = "3"
```

If the code input is a Git archive, unpack it under the writable workspace and use that expanded `research_execution` directory as `PTQ_PROJECT_ROOT`. Existing relative paths inside the project continue to work. The smoke requires PyTorch, NumPy and FileLock. Keep the GPU-capable PyTorch supplied by a compatible Kaggle image. The CPU-only requirements file is for local CPU environments. For the historical fixture also check torchvision, SciPy and scikit-learn, as listed in the CPU validation freeze. If versions differ, the recorded runtime identifies that reproduction boundary.

## Execute and recover

- **01_portability_smoke.ipynb.** Default budget deliberately checkpoints and pauses. Confirm `status.json` says `paused`. Save or download the entire run directory while it is available. In a fresh session, attach or unpack the saved run and set `PTQ_RESUME_FROM` to the directory containing `run.json` and `checkpoints/`. Keep `PTQ_RUN_ID`, revision, config and runtime identical. Set `PTQ_EPOCH_BUDGET=0` to finish it. Copying starts only when the destination has no run directory. If continuing in the same writable session, rerun the cell without restoring an older copy.
- **02_historical_preflight.ipynb.** Set `PTQ_SOURCE_CACHE` to a directory containing the pinned `source/` subtree, or set `PTQ_FETCH_SOURCES=1` with internet enabled to retrieve pinned files. Set `PTQ_CIFAR_ARCHIVE` to the attached public CIFAR-100 archive if available. Use a new `PTQ_PREFLIGHT_ID` for each attempt. Inspect `status.json`, `stdout.log`, `validation_results.json` and provenance. This notebook may report successful fixture recording while the historical execution gate remains blocked.
- **Persistence.** A checkpoint stored only in a live session cannot be relied on after a reset. Use small bounded invocations and save the paused or completed bundle as a durable output or download it between sessions. For a notebook version, remember that **Save & Run All starts in a clean session**. Attach the prior bundle as an input and explicitly restore it. [Kaggle notebook versioning](https://www.kaggle.com/docs/notebooks)

Never send a bundle with patient data, personal identifiers or unapproved membership scores through a public notebook or dataset. For the synthetic fixture, every record is generated. An approved scientific run still requires a sharing decision for its raw artifacts. [Run artifact contract](REPRODUCIBILITY_GUIDE.md)

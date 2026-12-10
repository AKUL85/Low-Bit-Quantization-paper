# Kaggle setup

The research partner operates Kaggle. Stage A.5 was tested locally; Kaggle GPU execution is still unverified. Use the same reviewed revision on the laptop and in Kaggle. [Result synchronization](RESULT_SYNCHRONIZATION.md)

1. Add the private code snapshot and attach the official Python archive as a separate input. Alternatively, the partner can clone the reviewed repository with their own authorized authentication. Keep credentials and sensitive artifacts out of the notebook.
2. Import [03_stage_a5_smoke.ipynb](notebooks/03_stage_a5_smoke.ipynb). Use the notebook accelerator selector to request GPU if desired. Review the displayed environment detection report before continuing. A request with `PTQ_DEVICE=cuda` fails if PyTorch cannot see a usable CUDA accelerator; `auto` may use CPU. Accelerator availability and session limits vary. Check the settings and current quota from the partner's account. [Kaggle notebook documentation](https://www.kaggle.com/docs/notebooks)
3. Use the GPU-capable PyTorch and matching torchvision supplied by the Kaggle image when compatible. Check imports for `torch`, `torchvision`, `numpy`, `yaml` (PyYAML), and `filelock`. If necessary, install missing support dependencies in that session, for example `python -m pip install PyYAML==6.0.3 filelock==4.2.4`, using the kernel interpreter as appropriate. Record installed versions with the doctor's output. The local CPU requirements lock is not the Kaggle GPU install command.
4. Set paths and experiment options through a notebook setup cell. The following are Kaggle conventions and placeholders; substitute attached input names. Keep output directories writable.

```python
import os

os.environ.update({
    "PTQ_PROJECT_ROOT": "/kaggle/input/team-code/research_execution",
    "PTQ_OUTPUT_ROOT": "/kaggle/working/ptq-runs",
    "PTQ_SOURCE_REVISION": "<reviewed-commit>",
    "PTQ_CIFAR_ARCHIVE": "/kaggle/input/public-cifar-10/cifar-10-python.tar.gz",
    "PTQ_DATASET": "cifar10",
    "PTQ_DEVICE": "cuda",
    "PTQ_A5_ID": "partner-a5-smoke",
    "PTQ_BATCH_SIZE": "4",
    "PTQ_WORKERS": "2",
})
```

Set optional `PTQ_CONFIG` to a path to the reviewed YAML copy. The notebook first writes an environment record, then runs a single forward-only smoke, checks exact checkpoint reload on the selected device, and verifies the run manifest. Record both output directories. Using this test on the archived dataset does not approve a scientific partition.

Run the exact duplicate inventory as a separate command in the configured project directory: `python -m scripts.stage_a5 prepare --dataset cifar10 --archive <attached-archive> --device cpu --output <new-directory>`. Expect exit 2 when duplicate adjudication is required. Do not set up or launch Prompt 4 from this notebook.

For the resumable synthetic training fixture, use [Notebook 01](notebooks/01_portability_smoke.ipynb); for source verification, use [Notebook 02](notebooks/02_historical_preflight.ipynb). The [notebook handoff](KAGGLE_EXECUTION_GUIDE.md) describes their settings. For a new Kaggle session, attach the transferred paused run and restore its bundle explicitly. [Checkpoint recovery](CHECKPOINT_RECOVERY.md) · [Result synchronization](RESULT_SYNCHRONIZATION.md)

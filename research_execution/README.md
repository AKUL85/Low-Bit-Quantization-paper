# Who Remains Exposed?

Portable execution project for **Utility-Controlled Membership Privacy Audits of Low-Bit Post-Training Quantization**. The development machine prepares and validates code. The execution partner runs approved configurations on their laptop or Kaggle and returns evidence. Read the partner checklist before a stage starts. [Authoritative proposal](../RESEARCH_GAP_AND_PROPOSAL.md) · [Research alignment matrix](RESEARCH_ALIGNMENT_MATRIX.md) · [Execution checklists](reports/EXECUTION_CHECKLISTS.md)

For the current infrastructure stage, start with [local setup](LOCAL_SETUP.md), [Kaggle setup](KAGGLE_SETUP.md), and [dataset preparation](DATASET_SETUP.md).

## What runs today

| Entry | Status | Research mapping |
| --- | --- | --- |
| Stage A.5 dataset/device smoke | Executable on a verified archive. Records untrained ResNet-18 forward/reload and environment evidence. Duplicate screening and candidate partitions are a separate command. | Infrastructure for V1 and Stage C. |
| Synthetic CPU/GPU smoke | Executable. Exercises target/reference training, W32/8/4/3/2 weight-only RTN, loss and development LiRA/RMIA variants, separate threshold/utility roles, groups, transitions, checkpoints and evidence packaging. | V1/V2/B1 support for RQ1/RQ2/RQ4 and C1/C2. |
| Historical preflight | Executable. Replays separate P093 BRECQ and P153 PQ fixtures from pinned sources. This runs the previously documented bounded synthetic fixture, optionally verifies CIFAR-100, and records the state of the gates. | A1–A2 and V1. [Historical context](reproduction/REPRODUCTION_FAILURES.md) |
| Historical A1/A2, CIFAR pilot, C1/C2 final audit and C3 controls | Blocked configuration records in [stages.json](configs/stages.json). The project does not supply a runnable historical experiment or final study pipeline yet. Author protocols, actual artifact provenance and the learned PTQ/defense implementations remain open for those stages. | [Plan and conditions](RESEARCH_ALIGNMENT_MATRIX.md) |

The smoke config uses generated 8×8 inputs and a tiny network. It is intended to verify execution and recovery. Its results are software evidence only. Synthetic thresholds use separate fixture labels. The scientific audit requires its own shadow/threshold protocol and validated attack settings.

## Local setup and smoke run

From `research_execution/` with Python 3.12 available:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-cpu.txt
.venv/bin/python -B -m scripts.run_smoke --device cpu --run-id local-smoke --epoch-budget 3
.venv/bin/python -B -m scripts.run_smoke --device cpu --run-id local-smoke
.venv/bin/python -B -m scripts.run_smoke --verify results/runs/local-smoke
.venv/bin/python -B -m scripts.run_smoke --device cpu --run-id local-independent
.venv/bin/python -B -m scripts.compare_smoke_runs results/runs/local-smoke results/runs/local-independent
```

On Windows, use `.venv\Scripts\python.exe` in place of `.venv/bin/python`. For local GPU installs, select a supported PyTorch CUDA wheel for the driver, install the pinned NumPy and FileLock versions, and use `--device cuda`. Keep any reported independent repeat on an equivalent runtime. [PyTorch installs](https://pytorch.org/get-started/previous-versions/)

Use `--output-root` to point execution at any writable directory. The default is `results/runs`. The runner stores each run under one directory so it can be transferred as a unit. Top-level `checkpoints/`, `results/{raw,processed,figures}/` and `logs/` are reserved workspace areas. The run bundles have their own copies of the applicable structure. The smoke writes raw arrays and metrics and has no figure deliverable. [Output and transfer contract](REPRODUCIBILITY_GUIDE.md)

For notebook execution and restoration across sessions, see the [Kaggle guide](KAGGLE_EXECUTION_GUIDE.md) and the two notebooks in `notebooks/`. No remote job submission, credentials or shared mount is required from the development machine.

A research stage is complete after successful execution, passing validation, verified raw artifacts, independent reproduction and team review. `smoke_validated` certifies only that the development runner passed its smoke checks and wrote an internally consistent bundle. Its status file keeps research completion false.

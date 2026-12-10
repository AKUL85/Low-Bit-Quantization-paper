# Local setup

Run these commands from the transferred `research_execution/` directory. Python 3.12 and the pinned CPU environment were used for local Stage A.5 validation. The code works in a CPU-only environment. Original P093/P153 training dependencies remain separate from this infrastructure environment.

```sh
python3 -m venv .venv-a5
.venv-a5/bin/python -m pip install -r requirements-stage-a5.txt
.venv-a5/bin/python -m pip check
.venv-a5/bin/python -B -m scripts.stage_a5 doctor --device auto --output results/runs/a5-local-environment
```

Use `.venv-a5\Scripts\python.exe` on Windows. For NVIDIA GPU use, create a separate environment, use the CUDA wheel selected for the installed driver, and keep the matching torchvision release. Install NumPy 1.26.4, FileLock 4.2.4 and PyYAML 6.0.3 in that environment. Use `doctor --device cuda` to require the accelerator. Inspect `run.json` for the detected device, driver-compatible PyTorch build, GPU inventory and package versions. `--device auto` selects CUDA when usable and otherwise CPU. [PyTorch installation selector](https://pytorch.org/get-started/locally/)

## Dataset and bounded smoke

Place the checksum-valid official archive in `datasets/`, pass a path with `--archive`, or reuse the known reproduction CIFAR-100 archive. Download requires explicit `--download` and a missing cache asset. [Dataset setup and roles](DATASET_SETUP.md)

```sh
.venv-a5/bin/python -B -m scripts.stage_a5 prepare --dataset cifar10 --device cpu --output results/runs/a5-cifar10-inventory
.venv-a5/bin/python -B -m scripts.stage_a5 smoke --dataset cifar100 --device auto --batch-size 4 --workers 2 --output results/runs/a5-local-smoke
.venv-a5/bin/python -B -m scripts.run_smoke --verify results/runs/a5-local-smoke
```

The preparation command exits 2 when exact duplicates block the fixed split. Read `duplicate-audit.json`; the run emits no role manifest in that case. The smoke loads real bytes and uses an untrained ResNet-18 in a single forward-only batch, independent of scientific eligibility. It records model-state integrity, untrained predictions, package versions and process memory. It produces no membership scores.

The batch size, workers, threads and device can be set in [EXPERIMENT_CONFIG.yaml](EXPERIMENT_CONFIG.yaml); `--batch-size`, `--workers` and `--device` override that invocation. Worker count 0 is the simplest CPU/Windows option. The command requires a fresh output directory; verify existing completed smokes using the command above. To exercise resumable training and score artifacts, use the previous [synthetic smoke commands](README.md#local-setup-and-smoke-run) with a fixed config, seed and run ID. To rerun the historical preflight separately, use the pinned fixture environment and commands in the [reproducibility guide](REPRODUCIBILITY_GUIDE.md#execute-and-resume). [Checkpoint recovery](CHECKPOINT_RECOVERY.md)

## Scientific execution gate

`python -m scripts.check_stage A1`, `A2` or `B1` reads each stage's disposition. Historical reproduction and the full CIFAR pilot are blocked. These commands do not issue training jobs. [Project status](PROJECT_STATUS.md)

# Reproducibility and handoff

## Transfer the code and inputs

The two machines can use unrelated absolute paths. Keep the directory tree within the source snapshot intact. Configuration values describe the experiment, while CLI and notebook settings describe paths on the execution machine.

1. Review and commit the desired code and configuration to a private team repository. Include `research_execution/` source, configs, notebooks and instructions. Include the proposal at the repository root for alignment review. Use the reviewed commit ID for a checkout on the partner machine or create a portable code archive from the repository root:

   ```sh
   git archive --format=tar.gz --output=ptq-code.tar.gz <reviewed-commit> research_execution RESEARCH_GAP_AND_PROPOSAL.md
   sha256sum ptq-code.tar.gz > ptq-code.tar.gz.sha256
   ```

   The partner verifies `sha256sum -c ptq-code.tar.gz.sha256`, extracts the archive and sets their working directory to the extracted `research_execution`. On platforms without `sha256sum`, compare the digest with an equivalent local SHA-256 tool. Record the commit through `PTQ_SOURCE_REVISION` or `--source-revision`. The runner also records exact Python source hashes.

2. Transfer data separately. `datasets/` is a local input area. Attach a separately versioned private input on Kaggle or keep an authorized copy on the partner's laptop. Pass the archive location via `--cifar-archive` or `PTQ_CIFAR_ARCHIVE` for historical preflight. The preflight checks the publisher CIFAR-100 Python archive MD5 and the known train and test member SHA-256 digests. The synthetic smoke requires no archive. [CIFAR-100 publisher](https://www.cs.toronto.edu/~kriz/cifar.html)

3. The historical preflight needs pinned source subsets. The development machine has them under `reproduction/source/`; copy that subtree as a separate source cache or use the preflight's `--fetch-sources` flag. Fetching uses pinned raw source URLs and validates SHA-256 before source execution. The [checksum inventory](reproduction/source-files.sha256) lists the expected paths. The existing `reproduction/validation_results.json` is a prior local record and remains untouched when the partner runs a new preflight.

## Execute and resume

Local Smoke CPU/GPU commands are in [README.md](README.md). The historical preflight dependencies include the package versions identified in the [validation freeze](reproduction/validation-requirements.txt). In a separate local CPU environment they can be installed and run as follows:

```sh
python3 -m venv .venv-preflight
.venv-preflight/bin/python -m pip install --index-url https://download.pytorch.org/whl/cpu -r reproduction/validation-requirements.txt
.venv-preflight/bin/python -B -m scripts.preflight_reproduction \
  --output-dir results/runs/historical-preflight \
  --source-cache reproduction \
  --cifar-archive datasets/cifar-100-python.tar.gz
```

Omit `--cifar-archive` if doing source fixtures only. Add `--fetch-sources` if the cache is unavailable and network access is allowed. Use a new preflight output directory each time. Sanity checks record the known source failures; the paper gates remain blocked. Inspect any stage from the project directory using `python -m scripts.check_stage A1` or the other stage ID from `configs/stages.json`. Exit status 2 records a block.

A smoke checkpoint is written atomically at the end of each completed epoch of a given target/reference model. It includes model and optimizer state plus epoch, role-mask digest and run identity. Seeds are derived from the fixed run seed, model role and epoch, so a fresh process can deterministically start the next epoch. An interruption redoes an unfinished epoch. Resume with the same output root, run ID and source/config/runtime identity. The runner will reject a mismatching checkpoint or config. A CPU-to-CUDA change creates a new run ID. A process lock prevents simultaneous writes to the same local directory. Use one active worker per run.

## Run bundle and return procedure

| File or directory | Purpose |
| --- | --- |
| `run.json` | Full configuration, source hashes, optional commit ID, Python/NumPy/PyTorch versions, device and deterministic runtime options. |
| `dataset.json`, `splits.json` | Generated dataset identity, record IDs, IN/OUT masks and member/threshold/population/utility roles. |
| `checkpoints/` | Target and reference weights, optimizer state and last completed epoch. |
| `results/raw/synthetic.npz` | Target/reference logits and predictions for each bit width, raw candidate scores, decisions, IDs, group labels and role masks. Use `numpy.load(..., allow_pickle=False)`. |
| `results/processed/metrics.json` | Synthetic utility, threshold and audit confusion counts, group TPR/FPR, paired member/nonmember transitions and null permutation check. |
| `results/processed/quantization.json` | Bit mapping, effective layer policy and per-layer ranges/scales for each model/width. |
| `logs/events.jsonl` | Per-epoch timing and loss plus scoring duration. |
| `status.json`, `manifest.json` | Stage status and, after validation, a complete file SHA-256 manifest. Scientific stages additionally require independent reproduction and team review. |

After a bounded pause or completion, return the entire run directory by private shared storage or a saved private notebook output. Before transfer, allow the invocation to stop writing. Example from the directory containing the run folder, with `RUN_ID` set to that folder's basename:

```sh
tar --exclude=.run.lock --exclude='.tmp-*' -czf "${RUN_ID}.tar.gz" "${RUN_ID}"
sha256sum "${RUN_ID}.tar.gz" > "${RUN_ID}.tar.gz.sha256"
```

The recipient checks the archive hash, extracts trusted bundles to a fresh directory, and then runs `python -m scripts.run_smoke --verify <extracted-run>` for a completed smoke. For a paused bundle, resume into a writable copy and verify the completed manifest. Transfer checkpoints only from people and environments authorized by the team. Do not commit credentials, virtual environments, datasets, checkpoints or result bundles to Git. The package ignores default generated artifact locations.

For independent software replay, run the same config with a fresh run ID on equivalent hardware/software and compare the two directories using `scripts.compare_smoke_runs`. The comparison checks exact array and split parity and ignores wall times. Hardware or dependency differences require separate metadata and require review before a scientific replication is credited. For scientific stages, maintain a review record that identifies the two executions, passing validation, raw output manifests, deviations and reviewer decisions. [Partner checklists](reports/EXECUTION_CHECKLISTS.md)

## Stage A.5 compute and dataset setup

Use [EXPERIMENT_CONFIG.yaml](EXPERIMENT_CONFIG.yaml) for portable compute defaults and fixed Stage C role sizes. Run the [local setup](LOCAL_SETUP.md) or [Kaggle setup](KAGGLE_SETUP.md) diagnostics and the forward-only [A.5 notebook](notebooks/03_stage_a5_smoke.ipynb). The dataset tool reuses verified archives and blocks split publication on exact duplicates. Preserve the original evidence and await approval for any change to role sizes or evaluation population. [Dataset setup](DATASET_SETUP.md)

The A.5 smoke records an untrained checkpoint reload, raw forward outputs, checksums, runtime and memory. The prior synthetic runner handles optimizer checkpoint/resume and attack-output plumbing. The paper-specific preflight remains separate. Verify or transfer each output using its stage-specific contract. [Checkpoint recovery](CHECKPOINT_RECOVERY.md) · [Result synchronization](RESULT_SYNCHRONIZATION.md) · [Stage status](PROJECT_STATUS.md)

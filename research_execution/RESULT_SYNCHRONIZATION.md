# Result synchronization

The development and execution machines exchange versioned inputs and checksummed outputs. The partner performs transfers through a private team repository, private Kaggle input/output or an approved file share. [Code transfer instructions](REPRODUCIBILITY_GUIDE.md#transfer-the-code-and-inputs)

## Before transfer

- Verify source revision and environment, the archive digest and the authorized role IDs. Keep ordinary Git commits limited to source, configuration, notebooks and approved small documentation. Datasets, checkpoints, membership/score arrays, and runtime output directories remain outside ordinary commits. Place output under the ignored `results/runs/` or an external run directory.
- Preserve the entire run directory. Stage A.5 stores `run.json` (source hashes, full YAML values, seeds, archive hash and device/dependencies), `status.json`, per-file `manifest.json`, and `logs/infrastructure.json` (runtime and memory). A preparation report includes exact duplicate IDs, and a clean candidate would include split IDs and private membership/reference masks. A forward-only smoke includes checkpoint hash/state and raw logits, predictions and official row indices. It performs no attack or quantization.
- A completed synthetic audit fixture includes quantizer scales/ranges, target/reference checkpoint hashes in its manifest, scores, predictions, threshold outcomes, subgroup metrics, transitions and epoch logs. Standing scientific requirements also include the realized FPR and counts, quantizer settings, trained-parent and reference hashes, and all analysis inputs. A failed run must retain its status/error and relevant logs even when a complete manifest was never written. [Existing bundle schema](REPRODUCIBILITY_GUIDE.md#run-bundle-and-return-procedure)

## Package and verify

After the producer has stopped writing, run from the directory containing the run folder:

```sh
RUN_ID=partner-a5-smoke
tar --exclude=.run.lock --exclude='.tmp-*' -czf "${RUN_ID}.tar.gz" "${RUN_ID}"
sha256sum "${RUN_ID}.tar.gz" > "${RUN_ID}.tar.gz.sha256"
```

Send the archive and checksum over a private transport. The recipient verifies `sha256sum -c`, extracts to a fresh directory, and runs from the project root:

```sh
python -m scripts.stage_a5 verify --run <extracted-a5-run>
python -m scripts.run_smoke --verify <extracted-completed-synthetic-run>
```

These verifiers check completeness and per-file SHA-256. A verified `blocked_duplicates` bundle is evidence that the integrity gate fired. A paused synthetic run has no final manifest, so verify the transport hash before resumption and the finished manifest afterward. Historical preflight uses its own source and dataset provenance files and must be shared under its own run ID.

Record the run and manifest hashes in the team review. Reproduce with matching source, parameters and data, then compare raw evidence instead of merging results by spreadsheet row. When two executions differ, keep both run directories and record the reason instead of overwriting either. Protect private role and membership files from public access. [Dataset role and privacy contract](DATASET_SETUP.md)

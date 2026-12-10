# Checkpoint recovery

Separate Stage A.5 device/dataset smoke, the synthetic resumable runner and scientific execution in the recovery log.

| Artifact | Recovery behavior |
| --- | --- |
| Stage A.5 `checkpoints/untrained-resnet18.pt` | Untrained state dict, stored atomically and SHA-256 checked. The smoke restores it with `weights_only=True`, strict keys and zero-tolerance output comparison on the same device. This is an inference-reload check. It has no optimizer or training epoch. Verify the finished bundle or execute a new smoke in a new output directory. |
| Portable synthetic `checkpoints/{target,reference-*}.pt` | Contains model, optimizer, completed epoch, run identity and membership mask hash. An interrupted epoch is replayed from the last completed one. Model/epoch RNG schedules derive from the fixed seed. |
| Future historical/pilot/scientific runs | Require a stage-specific resume contract matching the author or reviewed protocol. Record parent checkpoint, data manifest, model/optimizer/scheduler/scaler or RNG state as applicable and the durable resume boundary before training. The synthetic adapter does not launch these runs. |

## Restore a paused synthetic run

1. Stop the invocation cleanly with `--epoch-budget` where possible. Save the entire run directory and archive digest, including `run.json`, `splits.json`, checkpoint files and status. In Kaggle, save or download this bundle while it still exists. Session scratch space is not a durable checkpoint store.
2. On the next machine/session, verify the transport digest and extract the trusted bundle into a fresh writable output root. Avoid two writers in the same run directory. Copy rather than modify the attached read-only input. [Result synchronization](RESULT_SYNCHRONIZATION.md)
3. Run `python -m scripts.run_smoke --output-root <writable-parent> --run-id <same-id> --device <same-device>` from the project directory, adding the same config, thread count and source revision if they were provided originally. The runtime/code/config fingerprint and each checkpoint's role identity are checked before continuation.
4. When complete run `python -m scripts.run_smoke --verify <finished-run-directory>`. Then replay independently and compare using `scripts.compare_smoke_runs`. A different CPU/GPU backend or incompatible environment requires its own run ID and separate comparison.

For Kaggle, Notebook 01 automates copying from `PTQ_RESUME_FROM`. Match the GPU type, PyTorch/CUDA build and settings, and use `PTQ_EPOCH_BUDGET=0` to finish the synthetic fixture. Save & Run All starts in a fresh session. Attach a previously saved output explicitly to recover it. [Kaggle setup](KAGGLE_SETUP.md)

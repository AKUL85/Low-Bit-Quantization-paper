# Reproduction comparison

**Neither selected paper result was reproduced numerically.** Reproduction setup and limited validation ran locally. The P153 published-table configuration remains unresolved and the pinned PQ code failed source fixtures. The P093 author configuration and paper-scale compute remain unavailable. The main experiment gates are closed.

| Dimension | P093 historical anchor | P153 historical anchor |
| --- | --- | --- |
| Model and precision | CIFAR-100 / ResNet-18 / FP vs BRECQ W4A32. Learned weight rounding with FP activations. | CIFAR-100 / author ResNet-18 / FP vs undefended PQ W4A4. W4 on both weights and activation inputs in the inspected source. |
| Training | 100 epochs, SGD, half of official training per FP fit. | Public example: 50 epochs, Adam, batch 256, half of official training for target and a further half of the shadow partition per reference. |
| Calibration | 1,024 target-training records, fixed across the paper's quantizers. Actual IDs and reference-side calibration unresolved. | Public example requests 4,096 in-training records per model, with the pinned PQ observer loop capped at 2,560 forwarded records at batch 256. |
| Membership evaluation | LiRA online/offline at 0.1% FPR. 64 shadows with 32 IN and 32 OUT per record. Exact reference condition for each plot unresolved. | RMIA at 1% FPR. Example trains 64 quantizer-matched references; member and nonmember audit rows have different source splits. Example logs disagree with the plotting metric schema. |
| Paper-reported comparison | Figs. 2–3 show the chosen W4 setting near FP on accuracy and low-FPR TPR. | Table V FP 51.80% and W4A4 42.60% TPR. |
| Our benchmark results and historical runtimes | Unmeasured. | Unmeasured. |

The numerical TPRs use distinct nominal FPRs, attacks, reference constructions and data roles. Historical comparisons remain within each paper's design. [P093 record](P093_REPRODUCTION.md) · [P153 record](P153_REPRODUCTION.md)

## Environment and replay record

| Item | Installed or observed |
| --- | --- |
| Isolation | `research_execution/reproduction/.venv`, CPython 3.12.3, created by uv 0.13.13. |
| Framework | PyTorch **2.5.1+cpu**, torchvision **0.20.1+cpu**. CUDA build reports null and CUDA device availability false. No NVIDIA GPU or CUDA toolchain detected. |
| Dependencies | NumPy 1.26.4, SciPy 1.15.3, scikit-learn 1.7.2, Pillow 11.3.0 plus the pinned transitive dependencies in `validation-requirements.txt`. The dependency consistency check passed. This is the CPU fixture environment. P153's full Python 3.10/CUDA recipe was neither installed nor exercised. |
| Hardware | Ubuntu 24.04.4 LTS, Intel Core i5-1335U (10 cores, 12 logical CPUs), Intel integrated graphics, 7.4 GiB usable RAM (2.8 GiB available at preflight), and about 220 GiB free NVMe storage. |
| Git revisions | Priv-QDNN `0cdc75767569424a5a513e78e6133be16c88032f`. Upstream BRECQ `e455d62e93c70351961f8991c913b59435bd165f`. TensorFlow Privacy LiRA fixture `3e097227b7ffac7a5d42b8de4f6a9c57cad7fd22`. P093 author experiment repository remains unidentified. |

Workspace baseline is Git commit `8987ebc57e931360d7a358e246fb9dc20a062b8f`. The authoritative proposal and original sources were preserved. Exact selected configuration fields, fixture settings, source digests, environment pins, executable fixture and measured outputs are recorded alongside these reports. Downloaded source subsets and data are local runtime assets. The checksum manifest lists their required paths. Pin those versions and restore the files from the linked repositories if replaying on another host. Validate source digests and run the fixture from this directory.

```sh
uv venv --python /usr/bin/python3 .venv
uv pip install --python .venv/bin/python --index https://download.pytorch.org/whl/cpu -r validation-requirements.txt
sha256sum -c source-files.sha256
.venv/bin/python -B validate_sources.py
```

The existing environment already contains these packages. The replay regenerates fixture outputs and local example index roles using seed 41. It executes four timed synthetic ResNet-18 optimizer steps after two warm-up steps using batch 32 and four CPU threads. It does not launch the historical runs. [Configuration](configurations.json) · [Pinned environments](validation-requirements.txt) · [Source digests](source-files.sha256) · [Validation code](validate_sources.py) · [Results](validation_results.json) · [PyTorch CPU distribution](https://pytorch.org/get-started/previous-versions/#v251)

## Dataset integrity

The official CIFAR-100 Python archive was assembled from publisher byte ranges after whole-file requests timed out. It matched the publisher MD5 `eb9058c3a382ffc7106e4002c42a8d85` and has local SHA-256 `85cd44d02ba6437773c5bbd22e183051d648de2e7d6b014e1ef29b855ba677a7`. The verified archive contains 50,000 training and 10,000 test images, 100 fine classes with 500 training and 100 test examples each, and 20 coarse classes. Train/test member digests and validation timing are recorded in the JSON. This validates the shared public input asset. Each paper's historical membership assignment remains a separate provenance question. [Publisher dataset and checksum](https://www.cs.toronto.edu/~kriz/cifar.html) · [Validation results](validation_results.json)

## Compute decision

The bounded synthetic timings observed about **65–73 images/s** across three fixture invocations. The final complete validation invocation took **10.98 s** wall time with peak RSS **700,456 KiB**, including **2.10 s** for archive and split structure validation. These timings use synthetic data and a small batch. They only provide an order-of-magnitude local capacity check.

At that throughput, P093 one target plus 64 shadows at 25k × 100 epochs would be roughly **620–690 training-only hours** for that pool. P153's public three-trial example with 64 × 12.5k-record references and three × 25k-record targets at 50 epochs would be roughly **167–186 training-only hours for one configuration** at the same illustrative rate. The extrapolation omits repeated seeds beyond those counts, learned PTQ fits, queries, augmentation/data loading and failures. It cannot predict actual throughput in either historical environment. The estimates and the unresolved code fidelity issues make full-scale local runs unjustified for this stage. [Estimated workload inputs](configurations.json) · [Measured timing](validation_results.json)

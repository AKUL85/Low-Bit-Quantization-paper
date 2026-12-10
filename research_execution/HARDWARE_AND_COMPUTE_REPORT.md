# Hardware and compute report

Read-only host inspection on 10 December 2026. **This machine can support analysis and, after setup, small CPU validation runs.** The full historical replications and multi-seed reference-model study need measured throughput and a compute decision. Plan for access to a separate CUDA host for the substantial runs.

## Observed host and software

| Component | Observed |
| --- | --- |
| OS | Ubuntu 24.04.4 LTS, Linux 7.0.0-44-generic, x86-64. |
| CPU | Intel Core i5-1335U, 10 physical cores and 12 logical CPUs visible, AVX2/FMA available. Sustained throughput was unmeasured. |
| RAM and swap | 7.4 GiB usable RAM and 3.0 GiB available at the snapshot. 4.0 GiB swap, effectively unused at the snapshot. Visible cgroup memory limit was unlimited. Plan around available RAM and avoid concurrent models initially. |
| Storage | 476.9 GiB NVMe drive. Workspace and `/tmp` share the ext4 root filesystem (468 GiB total, 220 GiB available at inspection). Workspace consumed about 642 MiB including 286 MiB of Git data. |
| GPU and CUDA | Intel Raptor Lake-P UHD integrated graphics detected over PCI, using `i915` with a DRM render node. No NVIDIA PCI device, device node, `nvidia-smi`, `nvcc` or conventional CUDA installation was found. This host has no verified CUDA path or discrete VRAM budget. An Intel ML backend was not validated, so estimates assume CPU execution. |
| Active Python | `/usr/bin/python3` 3.12.3, pip 24.0, uv 0.13.13. No active virtualenv or Conda environment. No project lockfile or environment. |
| Available Python packages | NumPy 1.26.4, SciPy 1.11.4, pandas 2.1.4+dfsg, matplotlib 3.6.3 and ipykernel 6.29.3 were found. A `jupyter` module was detectable, with no `jupyter` metapackage metadata. |
| Missing in active Python | PyTorch, torchvision, scikit-learn, NetworkX, Opacus, Transformers, torchao, OpenVINO and Intel Extension for PyTorch were absent. PyTorch device probes were therefore unavailable. Poppler `pdftotext` and `pdfinfo` 24.02.0 are available. |

Sources for observed values were `lscpu`, `free -h`, `df -hT`, `lsblk`, `lspci -nnk`, device and executable checks, and Python import/package metadata. No training throughput, device inference time, CPU thermal behavior, memory peak or low-bit kernel behavior was measured.

## Feasibility by stage

| Work | Estimate for this setup |
| --- | --- |
| Evidence review, split-manifest tooling, numerical fixtures, tail statistics from cached scores | Suitable for local CPU. Compute from bounded chunks or memory-mapped arrays. |
| Quantizer unit checks, FP identity check, small CPU inference, and one short CIFAR/ResNet-18 smoke run | Plausible after a pinned CPU environment and approved data acquisition. Use small batches, one job and measured RSS. A smoke run would validate the software path and provide throughput data. |
| P093 historical anchor and P153 historical anchor | A full P093 64-shadow schedule entails many full trainings. P153's repository recommends Python 3.10 and CUDA 12.1 for typical runs, with method-specific requirements. Plan staged validation and budget a separate compatible CUDA environment for paper-scale runs. [Priv-QDNN setup](https://github.com/JeffffffFu/Priv-QDNN) |
| Proposed 3-target, 8–16-reference CIFAR-10 pilot | Feasibility is unconfirmed on this laptop. Reference training and learned PTQ fits are the major work. Estimate from the smoke run and carry the proposed pilot to CUDA if the cost exceeds the approved local budget. |
| Two-dataset final audit, extra reference pools, learned PTQ sweeps, DP tuning or NLP | Use separately budgeted accelerated compute. Determine final model counts from stability and statistical precision. Defer any low-bit latency claim until tested on the intended export backend. |

## Conditional sizing

Training time is approximately `models × epochs × training records / measured end-to-end images per second`. The rates below are illustrative inputs to the formula, with no claim that the host reaches them. At 20,000 records and 100 epochs per model, sustained rates of 50, 150 or 300 images/s give about 11.1, 3.7 or 1.85 hours per model. The initial 11–19 models (three targets and 8–16 shared references) would therefore take about 122–211, 41–70 or 20–35 training-only hours respectively. The standardized pilot's epoch count is still open. A P093-style cost illustration with one target, 64 references, 25,000 training records and 100 epochs gives about 301 training-only hours at 150 images/s for one seed. Repeating target seeds, extra development models, learned transforms, evaluation and failures add time. Compute cost should count unique trainings, per-checkpoint learned transforms and all score-query passes.

A model with 11.2 million FP32 parameters occupies about 44.8 MB for weights alone. At 67 checkpoints this is about 3 GB for FP weights, before optimizer state, metadata or stored variants. A single scalar FP32 score over the 45,000 membership-plus-threshold records takes 0.18 MB per model per view. Keeping 100-way logits takes 18 MB per model per view. As a conservative storage scenario, seven views across 67 models cost roughly 84 MB for one scalar each or 8.4 GB for full logits, before augmentation views, repeat draws and extra scores. Storing only required derived scores or streaming chunks keeps RAM use bounded. Keep checkpoint and membership provenance for every view. In a seven-view planning scenario, five are FP plus RTN variants and two are learned fits, so applying all views to 11–19 pilot models could require 22–38 learned fits even with shared training.

After approval, measure wall time per epoch, sustained throughput, peak RSS/VRAM, quantizer-fit time, scoring time and artifact bytes. Use the results to set the run budget. Fake-quantized weights can use ordinary floating-point kernels and storage. Any deployment comparison requires measured serialized bytes, memory and latency on a verified export path. [Proposal §8](../RESEARCH_GAP_AND_PROPOSAL.md)

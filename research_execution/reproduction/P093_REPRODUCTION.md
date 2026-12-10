# P093 reproduction · CIFAR-100 / ResNet-18 / BRECQ W4A32

**Status:** historical run blocked before target or reference training. Upstream BRECQ component checks passed. The paper-specific PTQ and membership audit remain unvalidated.

## Reproduction record

| Field | Record |
| --- | --- |
| Original reported result | Figs. 2(b) and 3 (CIFAR-100 center panels) show BRECQ W4 close to FP in test accuracy and online/offline LiRA TPR at 0.1% FPR. The plot gives roughly 70% test accuracy in both conditions. Exact values for the plotted W4 LiRA bars are unavailable. Table I reports 70.22% FP test accuracy for its CIFAR-100 comparison. Figure 2 captions its test accuracy as averaged across five seeds. [P093 Table I and Fig. 2–3](../../papers/2025_2512.15335.pdf#page=4) |
| Our measured result | No trained target/reference checkpoint, test accuracy or membership TPR. The validation results below come from controlled tensors and belong to the source fixture. |
| Configuration | CIFAR-100, predominantly ResNet-18 in the paper, FP versus asymmetric per-channel BRECQ **W4A32**. The source specifies 100 epochs, SGD with momentum 0.9, weight decay 0.0005, initial LR 0.1 and cosine annealing. Training uses random cropping and horizontal flipping and normalization, with normalization at test. Audit uses online/offline LiRA and nominal FPR 0.001. [P093 §IV-A](../../papers/2025_2512.15335.pdf#page=4) |
| Dataset split | The source uses 25,000 images (half the official training data) per FP fit and official test accuracy. It draws 1,024 calibration records from target training and holds them fixed across quantizers. Its 64-shadow construction gives 32 IN and 32 OUT per record. P093's actual target/shadow/calibration IDs remain unresolved. No substitute split was assigned. The public archive itself passed checksum and structure checks. [Archive verification](REPRODUCTION_COMPARISON.md#dataset-integrity) [P093 §IV-A](../../papers/2025_2512.15335.pdf#page=4) |
| Random seed | Source seed ledger unavailable. Validation seed **41** is a fixture setting. |
| Runtime and hardware | No historical training, learned block fitting, or audit ran. Source validation used local Intel Core i5-1335U CPU and PyTorch 2.5.1+cpu. [Shared environment and measured timing](REPRODUCTION_COMPARISON.md) |
| Deviations and open fidelity checks | P093's experiment commit, exact ResNet-18 stem/head rules, batch size, preprocessing constants, calibration record IDs and augmentations, BRECQ fitting overrides, and LiRA reference precision/variance handling for the selected bars are unresolved. The upstream BRECQ ImageNet driver is useful provenance for fixtures. An exact CIFAR reproduction requires study-specific settings. [Reproduction specifications](../literature/REPRODUCTION_SPECIFICATIONS.md) |

## Validation performed

For BRECQ commit `e455d62e93c70351961f8991c913b59435bd165f`, the asymmetric per-channel W4 fixture obtained code range **[0, 15]**, scales **[1, 2]** and zero points **[4, 4]**. The probes confirmed clipping at both ends and the expected rounding of half steps. The source's hard adaptive-rounding branch honored the supplied positive and negative alpha settings. The wrapper accepted weight quantization with activation quantization disabled. These checks use known toy weights and do not validate learned block fits or the paper's stem/head policy. [Versioned BRECQ code](https://github.com/yhhhli/BRECQ/tree/e455d62e93c70351961f8991c913b59435bd165f) · [Measured fixtures](validation_results.json)

The P049 online LiRA source fixture at `3e097227b7ffac7a5d42b8de4f6a9c57cad7fd22` scored the known synthetic member below the nonmember, consistent with the source negating scores for ROC. This checks scorer orientation on known masks. Historical P093 online/offline LiRA outcomes need actual target and reference checkpoints and masks. [LiRA source](https://github.com/tensorflow/privacy/blob/3e097227b7ffac7a5d42b8de4f6a9c57cad7fd22/research/mi_lira_2021/plot.py#L32-L103) · [Measured fixtures](validation_results.json)

**Gate:** obtain or approve a documented protocol reconstruction for unresolved P093 settings and a compute budget before proceeding with the historical training and full quantization sanity checks. [Failure and blocker log](REPRODUCTION_FAILURES.md)

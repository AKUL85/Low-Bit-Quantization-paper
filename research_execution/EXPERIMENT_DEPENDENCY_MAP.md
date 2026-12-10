# Experiment dependency map

This proposal implements the sequence in [the current research plan](../RESEARCH_GAP_AND_PROPOSAL.md). It preserves the historical reproduction arm, the paired FP/PTQ estimand and the separate validation-selected utility comparison. All execution begins after approval.

```mermaid
flowchart TD
  APPROVAL[User approval] --> A[Stage A Evidence and protocol lock]
  A --> HIST[Historical P093 and P153 anchors]
  A --> CHECKS[Data provenance and scorer and quantizer checks]
  CHECKS --> B[Stage B CIFAR-10 cost and stability pilot]
  HIST --> C[Review anchor deviations and freeze standardized protocol]
  B --> C
  C --> D[Stages C and D paired CIFAR-10 and CIFAR-100 audit]
  D --> E[Stage E prespecified group and record estimands]
  C --> F[Stage F development-selected utility controls]
  E --> REPORT[Stage G verified tables and release artifacts]
  F --> REPORT
  C --> OPTIONAL[Optional arms gated by evidence and budget]
```

| Stage | Inputs and proposed implementation | Output and downstream gate |
| --- | --- | --- |
| **A. Evidence and implementation lock** | Write separate reproduction sheets for P093 W4A32 BRECQ and P153 W4A4 PQ with their own split, calibration regime, attack, precision and endpoints. Pin artifact versions, verify repository-to-paper configuration, and record substitutions. Specify model/data provenance and reference membership ledgers. Check FP identity, quantizer range, clipping, scales, zero point, rounding, numerical backend and first/last-layer rules against known fixtures. Verify scorer behavior and source parity using P049/P086, and plan null checks from P032. | Historical sheets, pinned configurations and unit/sanity evidence. Before interpreting a historical reproduction, verify the actual recipe and document any missing source detail or performance discrepancy. An approximation is labeled as such. Preserve separate outputs. |
| **B. Cost and feasibility pilot** | Use the proposal's CIFAR-10/ResNet-18 pilot with three target seeds, 8–16 total shared references initially, FP plus W8/W4/W3/W2 RTN and one learned quantizer at W4/W3. Use inexpensive scores and RMIA for plumbing, compare LiRA stability as references grow, and record actual inclusion counts. Measure training, learning the quantizer, inference, analysis, memory and storage separately. A short CPU smoke run precedes the proposed pilot when needed for cost estimates. | Per-stage cost model and stability curve, including learned-fit costs on references. Select final target and reference counts from the prespecified precision and attack-budget criteria. A successful smoke test establishes basic operation. |
| **C. Freeze roles and access** | Pin versions, deduplicate and freeze immutable IDs. Apply the proposal's membership and development allocation below. Predefine class or independent difficulty groups and score-query knowledge and access. Freeze attack/scorer selection and orientation on shadow development targets before final membership labels become available. Keep label-only, released weights and multi-release arms distinct. | Reusable manifests and traceable checkpoints, with separate experiments for each access level. Use an approved data-role decision if deduplication changes available counts. |
| **D. Run paired audits** | From each exact FP parent produce weight-only variants at the proposed RTN bit widths and development-selected learned W4/W3 conditions. Use matched target/reference quantizer and calibration rules for the adapted arm, and FP references for the mismatch diagnostic. Preserve checkpoint and split pairing, attack budget and query access. Include FP identity and shuffled-label/null controls. Run same-architecture CIFAR-10 and CIFAR-100 comparisons. Validate exporter parity where supported. | Paired scores, predictive accuracy/NLL, measured false-positive counts, and per-condition data/recipe provenance. Check reference stability, supported utility and usable group counts before a headline comparison. |
| **E. Estimate exposure redistribution** | Estimate overall TPR at nominal 0.1% and 1% FPR and report realized FPR, counts, intervals and log-scale ROC. Keep 0.01% exploratory unless counts support it. Report group TPR/FPR at the common global operating point, and group-equal-FPR contrasts where calibration counts support them. Report paired detection transitions, ranks, and top-risk-set overlap. Use prespecified group interactions, multiple-testing handling and paired crossed record/target uncertainty. Repeat reference pools, calibration draws or threshold draws as feasible and state what remains conditional. | Main C1/C2 estimates and uncertainty. Small classes can contribute descriptive rates with counts. Group claims need sufficient negatives, stable scoring and the appropriate null controls. |
| **F. Compare comparable utility** | In a separate analysis select early-stopping/weight-decay settings using validation utility, then evaluate on the official test data. Precommit the accuracy tolerance (proposal starts at one percentage point), NLL and group utility reporting. Report where utility bands fail to overlap. Add DP-SGD/DP+PTQ only if fair tuning, appropriate normalization controls and accounting/calibration provenance are available. | Limited C3 comparison with held-out accuracy/NLL, subgroup utility and uncertainty. Report measured deployment costs only for verified exports and keep formal DP parameters distinct from empirical audit estimates. |
| **G. Summarize and release** | Preserve source versions, split IDs, configuration and checkpoint hashes, seeds, artifact sizes, score-derived outputs as appropriate, and a regenerable analysis path. Audit limits and conditional uncertainties. Substantive stopping criteria remain reference instability, unsupported group tails, utility collapse or nonoverlap, and newly established prior-art overlap. | Reproducible record and report, including controlled nulls or narrowed analyses when warranted. |

## Data and statistical gates

The standardized arm proposes a 40,000-record membership universe with 20,000 target members and 20,000 nonmembers. The remaining 10,000 development records contain 1,024 PTQ-calibration, 3,976 utility-selection and 5,000 threshold records. The official 10,000-record test set is held for final predictive utility. Keep the standardized calibration pool disjoint from target training. Retain P093's in-training calibration separately in the historical anchor.

For a prespecified online-LiRA operating point, threshold candidates must have compatible reference IN/OUT scores even though they are absent from final target training and calibration. Under the proposed 45,000-candidate reference schedule with 20,000 training records per reference, a 64-model pool averages about 28 IN and 36 OUT per candidate. Verify the realized counts and validate the approximation on held-out shadow targets. A separate shadow-target threshold protocol is the proposal's alternative. Use an explicit audit-ROC label if operating points are estimated on final ROC labels.

At nominal 0.1% FPR, 20,000 final nonmembers yield about 20 expected false positives under a fixed-rate model and the threshold set yields about five. Approximately 200 nonmembers per CIFAR-100 class yield 0.2 expected false positives at 0.1%. Predefine pooled groups where needed. At around 2,000 negatives, 1% FPR gives about 20 expected false positives and is the proposed principal group tail endpoint. Repeated records across targets do not create new independent negatives. Freeze minimum meaningful effects, tail precision and stability requirements after disjoint development and before the final audit.

## Conditional dependencies

- **Paired or multi-release arm** requires a fixed access model and comparison to a source-compatible P127 setup. Explicitly track whether release creation used training or private calibration data again.
- **Architecture effects** require comparing architectures on the same dataset. The original P153 pairing alone confounds architecture and dataset.
- **C4 training-versus-calibration membership** requires reviewing primary E1 evidence and deciding what question remains. Any approved factorial design must independently vary both membership roles and hold the trained parent fixed.
- **Accuracy-disparity mechanism, tabular or NLP expansion** requires a separately specified claim, evidence anchor, data provenance and measured budget. [Paper priorities](PAPER_PRIORITY_LIST.md) · [Missing resources](MISSING_RESOURCES.md)

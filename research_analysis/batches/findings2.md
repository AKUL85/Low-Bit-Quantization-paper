# Batch 2 evidence review

Status: 53 assigned records; 50 accessible local full texts reviewed through selected methods, experiments, results, discussion/conclusion and relevant appendix passages; 3 missing local PDFs (P068, P110, P113). The extraction is **not an exhaustive line-by-line reading of all 50 PDFs or proof/appendix audit**. The CSV explicitly records this coverage limitation. All findings below come from actual body text, not merely titles/abstracts. Numerical results are source-reported and have not been independently reproduced. PDF page numbers count physical PDF pages, including title pages.

The deliverable `research_analysis/tables/papers_batch2.csv` contains one record for each assigned paper, with the requested extraction fields. Missing architecture details remain explicitly unresolved where the inspected experimental setup did not specify them. Author future-work statements were checked against body/discussion/conclusion passages; where none was found, the negative statement is bounded to named inspected sections.

## Strong prior-art constraints on novelty

| Candidate claim | Verified prior art from this batch | Consequence for a proposal |
|---|---|---|
| INT3 is an unexplored precision regime | P023 LSQ, pp2,5–8, evaluates 3-bit weights/activations and distillation; P080 AWQ, pp3–4,10, evaluates INT3-g128; P134 FAQ pp3–4 uses 3-bit weight PTQ. | INT3 cannot be the contribution by itself. A precision-specific privacy phenomenon under rigorous controlled attacks could still be a hypothesis. |
| Combining two releases for membership inference is new | P092 FD-MIA, pp5–7, combines predictions from biased/fair versions and integrates with LiRA; explicitly reports TPR at 0.1% FPR. | Paired full-precision/quantized releases are an application of an established attack principle. Novelty requires an additional precision-specific mechanism, estimator or demonstrable phenomenon beyond concatenating scores. |
| Auditing membership of auxiliary rather than training data is new | P035, pp9–10 §5.3, directly audits MMD-validation data versus independent test data and reports highest attack advantage below1% under tested attacks. | General auxiliary-data membership auditing is investigated. A claim about PTQ calibration membership must distinguish calibration optimization, threat access and adaptive attacks, and check newer direct PTQ prior art. |
| Demographic membership privacy disparities are unexplored | P032 pp10,14–15 studies subgroup vulnerability, estimator bias, fairness and DP. P092 also separates majority/minority behavior. | A quantization-specific change in subgroup tail risk is a narrower hypothesis; use null-model and sample-size controls. |
| Privacy/utility comparison with DP is new | P029, P035 and P047 compare empirical defenses to DP; P062/P065/P071/P146 show strong dependence of DP utility on training design and tuning. | The gap is fair, well-tuned, threat-matched comparisons—not the mere inclusion of DP. |
| Curvature/saliency-based quantization-robust unlearning is new | P095 SURE; P116 Q-MUL; P125 writeback-precision analysis; P137 MANSU; P152 Fisher/loss-landscape regularization and layer selection. | This is a crowded active cluster. A generic quantization-aware unlearning method with selective updates is weak novelty. |
| Model confidence calibration/reference models for MIA are new | P017 Bayesian attacks; P044 conditional reference attacks; P056 reference-normalized MLM inference; P086 RMIA. | Precision-matched references may be an important experimental control; do not call reference calibration a new principle. No universal absence of matched-precision prior art is established by this batch. |

## Findings with particularly useful evidence

**P035 auxiliary-data membership.** Its MMD defense uses a validation set disjoint from target/shadow training and attack evaluation. The validation gradient is discarded (p9). Nevertheless, the authors explicitly recognize validation data as an input to training and run a validation-versus-test membership experiment (p10). The reported highest attack advantage is below1%. This is an empirical null result under the tested attack family, not a theorem that auxiliary-data use is harmless. A PTQ calibration study should specify whether calibration adjusts weights, scales, rounding, clipping or low-rank adapters, and establish independent calibration labels.

**P092 paired releases.** FD-MIA takes predictions from biased and fairness-adjusted models (p5). On a reported UTKFace score-based comparison, attack accuracy rises52.6% to60.2% and AUC52.8% to62.1%; low-FPR results are explicitly evaluated. The authors acknowledge modest improvements when fairness interventions preserve utility because the two predictions remain similar (p7). This is the closest bridge in this batch to a paired-release quantization audit. A new study should compare single-release and paired-release attacks with equal auxiliary information and account for the cost of training paired reference models.

**P032 subgroup bias.** Publication year is2022, not the2021 preprint year in the manifest, as verified by the parent against the primary PoPETs record. The paper uses Adult and a Texas hospital-charges binary task, which must not be conflated with Texas100. With200 target models, it detects subgroup disparities even when overall Adult vulnerability is0.4% (p14). Finite subgroup size can bias vulnerability estimates; the paper analyzes null-model bias and uses alternative threshold estimation when group-specific fitting is unstable. Any quantization subgroup study needs these controls before attributing differences to model precision.

**P047 versus P029: apparent pruning contradiction is conditional.** P029 reports pruning can lower attack accuracy, e.g. CIFAR100/VGG16 attack67.628% to58.61% while utility64.84% to66.93% (p4). P047 reports pruning can increase attack accuracy at comparable predictive accuracy (pp9–10); it introduces sensitivity-based SAMIA and tests adaptive defenses (p15). These studies differ in pruning objective, fine-tuning and attack design, so their results do not form a simple logical contradiction. P047 explicitly runs every configuration once because of compute cost (p8), and the original/pruned curves may use different attacks. A controlled replication must apply the same strongest available attack suite to each release.

**P104 code-LLM quantization evidence needs qualification.** Body pp4–5 gives1000 member and1000 nonmember code samples, static bitsandbytes4/8-bit quantization, and LOSS/MIN_K/ZLIB/REF attacks. Page7 reports average ROC-AUC reductions0.04% (static8-bit),1.1% (static4-bit) and8.8% (dynamic8-bit). Page8 contrasts a6.6% CodeBLEU loss against a1.6% AUC loss for Pythia70M. The conclusion that8-bit improves privacy is stronger than the small mean effect alone warrants. The local paper retains a placeholder conference header and questionable PyTorch3.9 wording; p5 uses the invalid phrase “negative p-value” and gives an unclear MIN_K description/formula. These are concrete reporting concerns, not reasons to fabricate corrected results. The data size cannot support precise extreme-low-FPR claims; ROC-AUC is not a substitute for tail-risk evaluation.

**P119 training dynamics are a confound.** Controlled70M/160M experiments on FineWebEdu and checkpoint analyses of larger models show learning-rate decay and weight averaging affect GPTQ3/4-bit robustness (pp4–6). Token count alone is not a clean causal explanation. Privacy comparisons should quantize the same source checkpoint and record schedule, averaging and optimizer history. The manifest uses2025 while the local manuscript says ICLR2026; cite version dates carefully.

**P125 numerical writeback controls.** The study separates bf16 round-to-nearest writeback from optimizer-state precision and compares stochastic rounding/FP32-master updates. Its conclusion requires joint learning-rate/early-stopping retuning and explicitly warns that stochastic rounding can sacrifice retain utility (p8). Wide-gap FP4/per-channel GPTQ recovery differs from group128 GPTQ/AWQ behavior. A broad statement that all4-bit quantization reverses unlearning would therefore be unsupported.

**P101 fairness of quantization has narrow scope.** It analyzes weight-only quantization of ResNet18 on UTKFace; activation quantization is excluded (p12). INT4-tuned hyperparameters are reused for other precisions, and QAT alone sometimes has lower FVO than Fair QAT. Page11 points to other datasets in an appendix, but this15-page local artifact ends with references on pp12–15; those promised additional results are unavailable. Group utility disparity is not itself membership privacy disparity.

**P086 cheap strong attacks.** Table2 (p6), averaged over10 target models, reports offline RMIA with2 references on CIFAR10 achieves AUC70.13% and TPR1.71% at FPR0.01%, versus online LiRA AUC63.97% and TPR0.76%. These are particular low-reference configurations, not universal dominance claims. The source's observed0%FPR column is an empirical zero count, not a zero population false-positive probability. This method is useful for a staged audit before committing to large shadow ensembles.

**P149 canaries are distinct from natural membership.** Table1 gives99.6±0.2% TPR at0.1%FPR for CIFAR10 OptiFluence canaries, but Table2 DP-SGD at epsilon1 yields1.6%TPR; Table3/§6.2 says MNIST epsilon<=2 lower bounds remain vacuous even with20,000 models. Input-space canaries do not yield tight DP auditing automatically. Peak optimization memory80GB on an H100 and a20-model influence initialization are explicit compute costs (p18). A feasible main study should not assume this as a cheap universal auditing baseline.

**P158 proxy-label and supervision controls.** Pages24–25 explicitly describe WikiMIA creation-date labels as proxies. LAR is trained with labels on20 repeated80/20 splits and reports AUC0.953–0.983 across five models; compared scalar scores generally are not fitted with the same label supervision. The generated-text task on pp26 onward is separate. Its Discussion p32 acknowledges threshold calibration and computation as unresolved. Strong benchmark separation does not establish identification of actual training membership without temporal-distribution controls.

## Methodological implications and bounded gap hypotheses

The strongest direction suggested by this batch is a **controlled audit of what precision changes hide, reveal or redistribute**, rather than proposing quantization as a generic privacy defense. This is an interpretation and a hypothesis, not a verified new contribution.

1. Use a ground-truth training-membership experiment with fixed source checkpoints, deterministic quantization variants and quantizer-matched reference attacks. Compare float and quantized targets using loss/entropy, LiRA and RMIA. Separate attack mismatch from changes in actual measurable leakage. A successful result may be a rigorous null or reversal of a claimed privacy improvement.
2. Add paired-release auditing as a secondary, explicitly prior-art-informed threat. Compare against FD-MIA-style joint-score likelihood calibration and naive score differences. Any claimed novelty must be in the precision-specific analysis or estimator, not two-release access itself.
3. Distinguish training membership from calibration membership with a factorial design: in/out of training crossed with in/out of calibration; hold distributions and sample counts fixed. Compare RTN with no calibration, activation-statistics methods, learned rounding and learned adapter methods. A tiny calibration set can make per-record inclusion meaningful, but that is a hypothesis requiring evidence.
4. Measure per-record and subgroup redistribution, including null-model diagnostics and bootstrap uncertainty. Use P032 to avoid biased subgroup conclusions and P059 to motivate reporting changed vulnerable sets. P059 only verifies the onion effect after training-data removal/retraining, so do not claim a quantization onion effect before testing it.
5. Treat DP-SGD as a formal-privacy reference with tuned utility, not as an empirical attack-accuracy label. Document privacy accounting, public-pretraining provenance and private hyperparameter selection. P062, P065, P071 and P146 show that poorly tuned DP baselines can be misleading.

## Benchmark and reproduction recommendations supported by this batch

- **CIFAR10/100 + ResNet/WRN:** broad overlap among MIA, pruning, quantization, DP and canary studies. Useful for controlled membership ground truth and sufficient nonmembers; still report competitive utility and avoid deliberately tiny training sets as the only regime.
- **Purchase100/Texas100:** many older attacks/defenses use them, supporting historical replication. Their processed versions and feature counts differ across sources. P032's binary Texas task is a different dataset/task.
- **ImageNet:** natural quantization benchmark in LSQ/AdaRound/DoReFa and MIA/RMIA, with greater compute cost; use as a confirmation stage if budget permits. Explicitly separate pretraining/finetuning from training from scratch.
- **UTKFace or Adult:** subgroup analysis grounded in P032/P092/P101; minimum subgroup counts and null-model bias checks required. Do not infer membership disparity from accuracy disparity.
- **Pythia/Pile code:** useful reproducibility starting point for P104 because pretraining data are documented; verify exact membership/deduplication and language/source distributions. WikiMIA should be a stress-test/proxy benchmark with temporal controls, not the primary ground truth.
- **MUSE/TOFU:** appropriate only for the separate unlearning-robustness question. P095/P125/P152 already establish extensive prior art. Preserve forget/retain/retrain comparisons and numerical update settings.
- **Quantizers:** RTN, LSQ or LSQ+ for QAT, AdaRound for learned PTQ, AWQ/GPTQ for LLM weight PTQ. Bit width, group size, first/last-layer precision, activation precision, calibration provenance and backend must all be recorded. Reusing published utility alone does not audit privacy.
- **Metrics:** full ROC plus TPR at prespecified attainable low FPRs, confidence intervals, precision at plausible membership priors, per-record/group risk, task utility, memory, runtime and reference-training cost. Do not pool balanced attack accuracy, unlearning PrivLeak, reconstruction ASR and DP epsilon as the same outcome.

## Availability and provenance notes

P068, P110 and P113 are unavailable in this assigned local batch. Their titles cannot establish findings or close novelty gaps. The parent may separately check retrieval. P059 names its efficient training pipeline but does not identify an architecture in inspected §3.2; P074 Appendix C names a CNN but omits layers; P092 inspected experimental setup does not name a backbone. These remain explicit reproduction limitations. Figure coordinates were not invented where only plots were available; the CSV records qualitative source conclusions or tabulated results instead.

The reference appendix below is generated from corpus bibliographic metadata; local text supports the findings, but not every DOI/year has been independently checked. The parent verified P032's2022 publication year. P119's preprint/conference distinction remains noted in its CSV row.

## Relevant references

- **P008** — Samuel Yeom; Irene Giacomelli; Matt Fredrikson; Somesh Jha (2018). *Privacy Risk in Machine Learning: Analyzing the Connection to Overfitting*. DOI: 10.1109/csf.2018.00027. https://doi.org/10.1109/csf.2018.00027

- **P017** — Alexandre Sablayrolles; Matthijs Douze; Yann Ollivier; Cordelia Schmid; Hervé Jeǵou (2019). *White-box vs Black-box: Bayes Optimal Strategies for Membership Inference*. DOI: 10.48550/arxiv.1908.11229. https://proceedings.mlr.press/v97/sablayrolles19a.html

- **P023** — Steven K. Esser; Jeffrey L. McKinstry; Deepika Bablani; Rathinakumar Appuswamy; Dharmendra S. Modha (2020). *LEARNED STEP SIZE QUANTIZATION*. DOI: 10.48550/arxiv.1902.08153. https://www.openreview.net/pdf?id=rkgO66VKDS

- **P026** — Markus Nagel; Rana Ali Amjad; Mart van Baalen; Christos Louizos; Tijmen Blankevoort (2020). *Up or Down? Adaptive Rounding for Post-Training Quantization*. DOI: 10.48550/arxiv.2004.10568. https://arxiv.org/abs/2004.10568

- **P029** — Yijue Wang; Chenghong Wang; Zigeng Wang; Shanglin Zhou; Hang Liu; Jinbo Bi; Caiwen Ding; Sanguthevar Rajasekaran (2021). *Against Membership Inference Attack: Pruning is All You Need*. DOI: 10.24963/ijcai.2021/432. https://doi.org/10.24963/ijcai.2021/432

- **P032** — Bogdan Kulynych; Mohammad Yaghini; Giovanni Cherubin; Michael Veale; Carmela Troncoso (2022). *Disparate Vulnerability to Membership Inference Attacks*. DOI: 10.2478/popets-2022-0023. https://petsymposium.org/popets/2022/popets-2022-0023.php

- **P035** — Jiacheng Li; Ninghui Li; Bruno Ribeiro (2021). *Membership Inference Attacks and Defenses in Classification Models*. DOI: 10.1145/3422337.3447836. https://doi.org/10.1145/3422337.3447836

- **P044** — Jiayuan Ye; Aadyaa Maddi; Sasi Kumar Murakonda; Vincent Bindschaedler; Reza Shokri (2022). *Enhanced Membership Inference Attacks against Machine Learning Models*. DOI: 10.1145/3548606.3560675. https://doi.org/10.1145/3548606.3560675

- **P047** — Xiaoyong Yuan; Lan Zhang (2022). *Membership Inference Attacks and Defenses in Neural Network Pruning*. DOI: 10.48550/arxiv.2202.03335. https://www.usenix.org/conference/usenixsecurity22/presentation/yuan-xiaoyong

- **P056** — Fatemehsadat Mireshghallah; Kartik Goyal; Archit Uniyal; Taylor Berg-Kirkpatrick; Reza Shokri (2022). *Quantifying Privacy Risks of Masked Language Models Using Membership Inference Attacks*. DOI: 10.18653/v1/2022.emnlp-main.570. https://doi.org/10.18653/v1/2022.emnlp-main.570

- **P059** — Nicholas Carlini; Matthew Jagielski; Chiyuan Zhang; Nicolas Papernot; Andreas Terzis; Florian Tramèr (2022). *The Privacy Onion Effect: Memorization is Relative*. DOI: 10.52202/068431-0964. https://doi.org/10.52202/068431-0964

- **P062** — Soham De; Leonard Berrada; Jamie Hayes; Samuel L. Smith; Borja Balle (2022). *Unlocking High-Accuracy Differentially Private Image Classification through Scale*. DOI: 10.48550/arxiv.2204.13650. https://arxiv.org/abs/2204.13650

- **P065** — Xinyu Tang; Ashwinee Panda; Vikash Sehwag; Prateek Mittal (2023). *Differentially Private Image Classification by Learning Priors from Random Processes*. DOI: 10.52202/075280-1557. https://doi.org/10.52202/075280-1557

- **P071** — Kamil Adamczewski; Yingchen He; Mijung Park (2023). *Pre-Pruning and Gradient-Dropping Improve Differentially Private Image Classification*. DOI: 10.48550/arxiv.2306.11754. https://arxiv.org/abs/2306.11754

- **P077** — Milad Nasr; Jamie Hayes; Thomas Steinke; Borja Balle; Florian Tramèr; Matthew Jagielski; Nicholas Carlini; Andreas Terzis (2023). *Tight Auditing of Differentially Private Machine Learning*. DOI: 10.48550/arxiv.2302.07956. https://arxiv.org/abs/2302.07956

- **P080** — Ji Lin; Jiaming Tang; Haotian Tang; Shang Yang; Wei-Ming Chen; Wei-Chen Wang; Guangxuan Xiao; Xingyu Dang; Chuang Gan; Song Han (2024). *AWQ: Activation-aware Weight Quantization for On-Device LLM Compression and Acceleration*. DOI: 10.48550/arxiv.2306.00978. https://proceedings.mlsys.org/paper_files/paper/2024/hash/42a452cbafa9dd64e9ba4aa95cc1ef21-Abstract-Conference.html

- **P086** — Sajjad Zarifzadeh; Philippe Liu; Reza Shokri (2024). *Low-Cost High-Power Membership Inference Attacks*. DOI: 10.48550/arxiv.2312.03262. https://proceedings.mlr.press/v235/zarifzadeh24a.html

- **P092** — Tian, Huan; Zhang, Guangsheng; Liu, Bo; Zhu, Tianqing; Ding, Ming; Zhou, Wanlei (2024). *When Fairness Meets Privacy: Exploring Privacy Threats in Fair Binary Classifiers via Membership Inference Attacks*. DOI: 10.24963/ijcai.2024/57. https://www.ijcai.org/proceedings/2024/57

- **P095** — Zhiwei Zhang; Fali Wang; Xiaomin Li; Zongyu Wu; Xianfeng Tang; Hui Liu; Qi He; Wenpeng Yin; Suhang Wang (2025). *Catastrophic Failure of LLM Unlearning via Quantization*. DOI: 10.48550/arxiv.2410.16454. https://proceedings.iclr.cc/paper_files/paper/2025/file/ba79fb5c4fe70050752f20c90c5f07ca-Paper-Conference.pdf

- **P101** — Abhimanyu Bellam; Jung-Eun Kim (2025). *Explaining How Quantization Disparately Skews a Model*. DOI: 10.48550/arxiv.2509.07222. https://arxiv.org/abs/2509.07222

- **P104** — Md. Nazmul Haque; Hua Yang; Zhou Yang; Bowen Xu (2025). *How Does Quantization Impact Privacy Risk on LLMs for Code?*. DOI: 10.1109/aiware69974.2025.00013. https://doi.org/10.1109/AIWARE69974.2025.00013

- **P116** — Yujia Tong; Yue Wang; Jingling Yuan; Chuang Hu (2025). *Robust Machine Unlearning for Quantized Neural Networks via Adaptive Gradient Reweighting with Similar Labels*. DOI: 10.1109/iccv51701.2025.01916. https://doi.org/10.1109/iccv51701.2025.01916

- **P119** — Albert Catalan-Tatjer; Niccolò Ajroldi; Jonas Geiping (2025). *Training Dynamics Impact Post-Training Quantization Robustness*. DOI: 10.48550/arxiv.2510.06213. https://arxiv.org/abs/2510.06213

- **P125** — Weiye Yuan; Xue Yuan (2026). *BFloat16 Writeback Freezing Makes LLM Unlearning Fragile to Wide-Gap Four-Bit Quantization*. DOI: 10.48550/arxiv.2611.38614. https://arxiv.org/abs/2611.38614

- **P137** — Saisab Sadhu; Pratinav Seth; Vinay Kumar Sankarapu (2026). *Forgetting That Sticks: Quantization-Permanent Unlearning via Circuit Attribution*. DOI: 10.48550/arxiv.2605.15138. https://arxiv.org/abs/2605.15138

- **P146** — Aki Rehn; Linzh Zhao; Mikko A. Heikkilä; Antti Honkela (2026). *On Optimal Hyperparameters for Differentially Private Deep Transfer Learning*. DOI: 10.48550/arxiv.2510.20616. https://proceedings.iclr.cc/paper_files/paper/2026/hash/895834beb08f2806edf3e998851ec2ff-Abstract-Conference.html

- **P149** — Mohammad Yaghini; Michael Aerni; Junrui Zhang; Nicolas Papernot; Florian Tramèr (2026). *OptiFluence: Principled Design of Privacy Canaries*. DOI: not recorded. https://proceedings.mlr.press/v306/yaghini26a.html

- **P152** — Jialu Wang; Jianing Deng; Shuqing Luo; Yuanzhe Li; Dongwei Wang; Jingtong Hu; Huanrui Yang; Song Wang; Tianlong Chen (2026). *Quantization-Robust Unlearning through the Lens of Retain-Forget Loss Landscapes Interaction*. DOI: 10.48550/arxiv.2609.27355. https://arxiv.org/abs/2609.27355

- **P155** — Shigeng Wang; Chao Li; Yangyuxuan Kang; Jiawei Fan; Zhonghong Ou; Anbang Yao (2026). *SliderQuant: Accurate Post-Training Quantization for LLMs*. DOI: 10.48550/arxiv.2603.25284. https://arxiv.org/abs/2603.25284

- **P158** — Jiajun Sun; Zhanrui Cai (2026). *Token-Level Likelihood-Array Regression for Membership Inference and AI-Generated Text Detection*. DOI: 10.48550/arxiv.2608.22179. https://arxiv.org/abs/2608.22179

# Batch 1: source-grounded extraction and novelty constraints

## Coverage and verification boundary

This batch contains 54 corpus records. `../tables/papers_batch1.csv` has one row per record, including problem, methods, models, datasets, benchmarks, reported results, author-stated limitations, reader-inferred limitations, future work and PDF-page locators. All 54 received inspection of actual local full-text content beyond the abstract; selected experimental/theoretical sections and discussion/conclusion passages were read. The extraction is **section-based, not an exhaustive reading or proof audit of every page and appendix**. Individual `read_scope` fields delimit coverage. This distinction must survive incorporation into the final report.

A second pass filled experimental settings, checked author discussion/limitations/future-work sections, and replaced vague extraction placeholders with findings or explicitly bounded missing-information statements. Remaining unresolved examples include NoiseDA's exact backbone in the checked experimental sections, and exact identity of source-labelled LLAMA2 checkpoints in P106 (whose reference points to OpenLLaMA). No experiments were reproduced. Bibliographic metadata is inherited from the corpus except local-PDF corrections; publisher/DOI existence checks are the parent review's separate task. No original research files were modified.

The terms **verified in local text**, **interpretation**, and **hypothesis** below are deliberately different. Local-text verification means the source actually states the claim, not that its experimental conclusion has been independently reproduced. Authors' novelty claims and privacy claims are not accepted automatically.

## Findings that materially change the proposed novelty

### P124: INT3, low-FPR attacks and security indicators already exist

**Verified in local text:** Aubinais et al., *An Indicator of Membership Inference Security in Post-Training Quantized Models*, AISTATS 2026, PMLR 300, local arXiv v2 dated 26 May 2026, develops an asymptotic ERM analysis under assumptions A1–A4 and a loss-gap/variance membership-security indicator. The computation uses low-loss training trajectories to avoid enumerating quantization procedures (PDF pp3–5).

- Synthetic experiments use Gaussian mixtures in R128, a single-layer classifier, 300 independent experiments, and compare quantizer rankings. The mean Spearman rank correlation is 0.86; roughly 15 trajectory runs stabilize rankings relative to the larger comparison budget (p6).
- Qwen2.5-Instruct 0.5B is fine-tuned with LoRA rank 64 on approximately 10000 SMolInstruct examples per model, 20 models, 10 epochs and 22 checkpoints. Evaluated quantizers include GPTQ **2/3/4/8 bits**, HQQ **1/2/3/4/8 bits**, and BitsAndBytes 4/8 bits (p7). Supplemental larger models include Ministral7B and Llama3-8B.
- The paper includes **offline LiRA with 35 OUT reference models and low-FPR ROC evaluation**, not just balanced accuracy (p8, Figure4).
- Downstream drug-property experiments use GraphMVP, 3DInfomax, MolR and ChemBERTa-MTR embeddings, two-layer MLPs with hidden width128 and TDC ADMET tasks (pp8–9).
- Authors acknowledge that none of the tested methods jointly achieves strong utility and security, and propose restricting the adversary class and using QAT to optimize the security indicator jointly with task loss (§5, pp8–9).

**Interpretation:** Claims such as “first INT3 membership study,” “first low-FPR quantization privacy audit,” or “first quantization privacy indicator” are contradicted by this paper. A new finite-sample mechanism, subgroup-conditioned effect or robust evaluation result would need to be distinguished from this exact prior art. The indicator is not a universal finite-sample DP guarantee.

### P127: paired releases, multiple releases and newly vulnerable members already exist

**Verified in local text:** Li et al., *CompLeak: Deep Learning Model Compression Exacerbates Privacy Leakage* (2026) studies single compressed models, paired original/compressed outputs and multiple compressed releases. Its adversary knows architecture/compression configuration, has disjoint auxiliary data from the same distribution, and sees prediction posteriors (PDF p5). Shadow models are compressed to match the target procedure (p8).

- Main classic-model quantization is **INT8 QAT**, explicitly chosen for framework support and accuracy (§4.2, p6). Other operations are pruning and weight clustering. Datasets/models include CIFAR-10/ResNet18, CIFAR-100/ResNet50, MiniImageNet/VGG16, TinyImageNet/MobileNetV2 and Location/FCN.
- It reports **TPR at 0.1% FPR**, balanced accuracy and AUROC. Table3, PDF p7, gives MiniImageNet/VGG16: best single FP TPR **1.6%**, best single quantized TPR **1.3%**, paired RF TPR **81.0%**; paired balanced accuracy **91.1%**, AUROC **98.3%**. These are percentages at the specified operating point, not AUC values.
- Paired features include sorted/concatenated posterior vectors and label information, with logistic-regression/random-forest meta-classifiers (p8).
- It explicitly examines newly vulnerable members and KNN-Shapley data values, and applies attacks to BERT-base/GPT-2 fine-tuned on SST-5 with dynamic INT8 PTQ (pp9–10).
- It tests DP-SGD defenses on the Location classifier (Opacus, delta1e-5, clipping1, noise multipliers0.2/0.5) and pruning; this is **not** an iso-utility low-bit weight-only PTQ/DP comparison (p10, Table6).
- Multiple-release attacks combine losses across compressed variants and paired attack outputs. Fine-tuning with 90%/50%/10% of the original data is studied. Increasing release count and comparing compression against duplicated independently trained models are included (pp11–13, Tables9–11 and §6.4).
- No explicit future-work agenda appears in the checked §7 conclusion (pp13–14).

**Interpretation:** “First paired-release quantization MIA,” “first multiple-release attack,” “first individual-risk redistribution analysis,” “first NLP compression-MIA audit,” and “first comparison with DP-SGD” are unsafe novelty claims. However, data-reusing QAT and genuinely post-training deterministic quantization are different interventions.

**Mathematical distinction for the final report:** If full-precision weights are already public and quantization is a deterministic, known, data-independent function of those weights, the quantized checkpoint can be computed by an unrestricted white-box attacker. It cannot increase information over those already-public weights. An observed improvement for a limited attack still matters operationally but should be described as more exploitable signal under that attack/access model. Calibration using additional private records or QAT using training records changes this argument. This is a logical interpretation, not a reported CompLeak theorem.

### P121 plus P016/P019: subgroup utility harm is established; subgroup membership harm is a different outcome

**Verified in local text:** Liu et al., *Understanding the Unfairness in Network Quantization* (2025), uses Taylor-based excess-loss bounds involving gradient norm and Hessian trace, with signed symmetric weight-only PTQ/QAT and INT16/8/4 (PDF pp3–6). Datasets include UTKFace, FER2013, CIFAR-10, MNIST and imbalanced variants. Models include ResNet50, VGG19 and ResNet18.

ResNet50/UTKFace maximum subgroup excess-loss gap phi increases from **2.4% at INT16 to 18.8% at INT4 PTQ**, and is **25.4% at INT4 QAT** (Table3, p9). Random-erasing augmentation reduces the QAT gap to **4.0%**. The paper measures accuracy/loss fairness, **not membership-inference fairness**. Future work explicitly names detection/NLP and mitigation beyond augmentation (§7, p8).

Hooker et al.'s P016 identifies compression-sensitive examples and studies robustness/subgroup utility across CIFAR-10, ImageNet and CelebA; P019 uses ResNet18/CelebA and 30 models per compression level to study subgroup FPR/FNR under pruning and INT8 PTQ. Their CIE/PIE sets are not validated membership-risk sets.

**Interpretation:** An overlap between compression-sensitive utility examples and membership-vulnerable examples is a defensible hypothesis, not an established bridge. “Quantization disproportionately harms minority groups” is already known for utility. A privacy proposal must define membership harm separately, include adequate subgroup nonmembers and control initial subgroup loss/difficulty.

### P076/P106/P145: distillation does not automatically protect teacher records

**Verified in local text:** Jagielski et al., *Students Parrot Their Teachers* (2023), adapts LiRA to private-teacher, private-student and self-distillation settings. On the worst 5% of examples, reported vulnerability reduction is less than 8 percentage points on CIFAR-10, 5 on Purchase and 4 on Texas (PDF p6, Figure3). Hundreds of shadows/over 1000 evaluated models make this stronger evidence about individual risk than a single trained pair. Deduplication of teacher/student data does not eliminate the observed tail (p11).

P106, *Membership and Memorization in LLM Knowledge Distillation*, uses Dolly-15k random splits: 5500 teacher records, 5500 student records, 1000 validation and 500 test; attacks use 1000 teacher members and 1000 validation nonmembers (p4). GPT-2, OPT and source-labelled LLAMA2 families, seven attacks and per-block heterogeneity are evaluated. Authors explicitly leave theory and mitigation to future work (§9, p9).

P145, *On Membership Inference Attacks in Knowledge Distillation*, uses ArXiv/Pile versus WebInstructSub-prometheus nonmembers and WikiMIA temporal membership labels (§4.1, p4). It reports student/teacher leakage comparisons but its data construction can confound domain/time with membership. Its sentence describing Gemma as “trained on WikiMIA” does not establish exact pretraining membership. Treat these results as lower-confidence supporting evidence, not as a clean causal KD experiment. Authors acknowledge limited families/domains and lack of formal defenses (pp8–9).

**Interpretation:** Retention or redistribution of individual risk is already established for distillation and studied for compression. Novelty needs a specific post-training intervention/mechanism and rigorous controls, not just transferring the question to another compressor.

### P154/P100/P103: repeatability, reference adaptation and cheap risk proxies already have strong prior art

**Verified in local text:** P154, *Revisiting the LiRA Membership Inference Attack Under Realistic Assumptions*, tests shadow-calibrated thresholds, membership priors of 1%/10%/50%, anti-overfitting/transfer learning and repeated vulnerable sets. On its 12-seed CIFAR-10 example, all-run Jaccard agreement at the extreme 0.001% FPR tail is **7.6%**, while global score rankings are more stable (pp8–9). Authors emphasize instability near the cutoff and explicitly state that this does not imply absence of risk for a fixed deployed model (p13). It does not establish a formal upper bound on privacy merely because its prose uses that phrase.

P100 estimates model-level LiRA vulnerability without reference training using a variance-ratio/mean-shift analysis and loss-distribution proxies. It covers 10 image architectures on MNIST/CIFAR-10/CINIC-10/CIFAR-100, GPT-2 on C4 and Pythia on Pile; reported prediction RMSEs are **0.036** for image LiRA, **0.018** for GPT-2 LiRA and **0.024** for Pythia RMIA (pp7–9). This is model-level evidence, not subgroup-level certification.

P103, GLiRA, distills target behavior into reference models with matched/mismatched architectures on CIFAR-10/100/CINIC-10. Table1 reports ResNet34/CIFAR-100 TPR **17.62%** at 0.1% FPR for GLiRA-MSE versus **9.13%** for LiRA. Authors note KL instability and temperature sensitivity and propose cheaper shadows (pp5–11).

**Interpretation:** A new attack must compare against quantizer-matched references and existing architecture-adaptive references. Stable per-example sets cannot be assumed from a one-seed ranking. A loss-based risk predictor must be compared with P100 and P124 before a new indicator is proposed.

### P094/P085: benchmark provenance can dominate apparent LLM MIA performance

**Verified in local text:** Das et al., *Blind Baselines Beat Membership Inference Attacks for Foundation Models* (2025), obtains **99.0% AUROC and 94.7% TPR at 5% FPR** on WikiMIA with a model-blind bag-of-words baseline (PDF pp4–6). P085 similarly finds that temporal shift inflates attacks relative to matched-distribution Pile membership tests (pp3–4,8–10). P064's WikiMIA construction uses recent events as nonmembers and old events as members, and distinguishes length/paraphrase settings (p4).

**Interpretation:** WikiMIA alone is unsuitable as evidence that quantization changes membership leakage. Known random inclusion/exclusion or controlled fine-tuning, together with model-blind text/domain/date baselines, is preferable. Dataset names recurring across papers do not guarantee identical membership labels or a fair comparison.

### P160: output stability already has a mechanistic analysis

**Verified in local text:** Chen et al., *Why Does Post-Training Quantization Work?* (2026), derives hidden-error recurrence, tests removal/reversal of counteraction, and analyzes head geometry and margins. For Qwen3-32B it reports **81.8%** counteraction cancellation and error multipliers **2.94x/8.41x** when removed/reversed; mean six-task accuracy degradation is **0.43 percentage points** (PDF pp5–6,16). Limitations include single-next-token analysis, aggregate rather than per-trajectory behavior, and a uniform-direction assumption (§5.4, p9). About **0.28%** extreme positions are excluded from one aggregate and then discussed separately (§5.3).

**Hypothesis:** Rare positions with large quantization-induced likelihood changes could disproportionately affect low-FPR MIA. This is not demonstrated by P160. A privacy-mechanism contribution must add membership-conditioned evidence beyond this existing output-stability explanation.

## Cross-paper gap candidates requiring the parent corpus-wide check

These are **bounded interpretations**, not claims that no existing paper addresses them.

| Candidate | Existing coverage | Specific unresolved question in the checked sections | Required comparator/control |
|---|---|---|---|
| Utility-matched subgroup and record-level PTQ risk | P121/P016/P019 utility heterogeneity; P127 individual risk; P076 distillation tail | Under controlled PTQ, do aggregate leakage reductions conceal reproducible subgroup increases at equal predictive utility? | Pre-registered groups; repeated target/shadow seeds; subgroup FPR and confidence intervals; baseline loss/difficulty adjustment; quantizer-matched attacks |
| Mechanism linking rounding to membership likelihood changes | P124 security indicator; P160 output-error recurrence; P100 loss-distribution proxy | Can a mechanistic PTQ feature explain held-out changes in low-FPR membership risk beyond existing indicators? | P124/P100 predictors; quantization-error magnitude, margins, influence/curvature proxies; held-out architectures and quantizers; matched utility |
| Robust privacy-aware precision allocation | P124 proposes security-aware QAT; P121 augmentation mitigates utility unfairness | Does constrained layer/group precision allocation improve held-out worst-group empirical privacy at fixed utility and storage? | Uniform precision; task-only mixed precision; random allocation; fixed budget; validation/audit separation; adaptive attacks |
| Evaluation calibration under quantizer mismatch | P127 matched compressed shadows; P103 architecture adaptation; P154 threshold transfer | How much apparent privacy improvement is attack miscalibration when only quantizer configuration changes? | FP references versus matched references; GLiRA; calibrated held-out nonmembers; achieved FPR; common compute budget |

Broad “calibration membership is unexplored” must not be claimed. Parent identified an external unresolved novelty threat titled *The Calibration Set Is in the Checkpoint: How Release Geometry Governs Membership Leakage in PTQ* (OpenReview lL0RG6hq8D, ICLR2027 submission); primary full text has not been verified in this batch. This is a search lead/novelty risk, not evidence for any result.

## Benchmarks and controls supported by this batch

- **Feasible primary vision audit:** CIFAR-10/100 with ResNet18 and a WideResNet variant recur in P049/P100/P103/P118/P127/P154. Use controlled random IN/OUT splits and shared underlying target seeds across quantizers. Exact source models and splits differ; adopt one declared protocol rather than pooling numbers from tables.
- **Subgroup extension:** UTKFace/FER2013 connect to P121; CelebA/ResNet18 connects to P019/P118. Do not use protected-group classification error as a privacy metric. Groups need sufficient independent nonmembers for their claimed FPR.
- **NLP extension:** SST-5/BERT or GPT-2 enables direct comparison with P127; Dolly-15k enables a controlled fine-tuning/distillation counterpart to P106; C4/GPT-2 with randomized inclusion is supported by P100. Chemical-domain Qwen2.5/SMolInstruct is closer to P124 but narrower and more expensive.
- **Quantization baselines:** RTN, GPTQ/OPTQ and relevant HQQ variants must include INT3 if central; P070 and P124 already cover it. P055/QDrop and P079/AE-Qdrop add data-reconstruction/calibration algorithms, but W2A2 must not be described as weight-only quantization. Record weight and activation bits, scale/group metadata and actual bytes.
- **Attack suite:** LOSS; online/offline LiRA; RMIA via P118/P100; GLiRA if architecture mismatch is studied; CompLeak SR/MR only when the release/access policy warrants them. Give adaptive attacks equivalent computational budgets, reference data and knowledge. Near-chance attacks are lower-bound evidence, not certificates.
- **Metrics:** AUROC plus TPR at 1%/0.1% FPR when supported by sample size; achieved FPR on held-out nonmembers; PPV under explicit priors; subgroup rates and record-level stability over independently retrained targets. P154 motivates separating score-ranking agreement from extreme thresholded-set overlap. Use binomial confidence intervals and clustered uncertainty for repeated/overlapping records.
- **Utility and deployment:** Accuracy/perplexity plus relevant subgroup utility; calibration/training cost; serialized size including scales; actual runtime on a stated device. P067/P028/P148 show that nominal bits and deployment gains are not interchangeable.
- **DP comparator:** P004/P034/P040 establish training/accounting tools; P127/P061 already compare empirical compression defenses with DP-SGD. Hold architecture, pretraining and utility targets fixed. Deterministic postprocessing preserves an existing DP guarantee; noisy gradients without a complete accountant/adjacency specification are not automatically certified DP (relevant to P148).

## Distinctions preventing spurious contradictions

“Quantization lowers privacy leakage” in Gecko/SNN/FL studies and “compression increases leakage” in CompLeak can coexist: they differ in training intervention, member definition, model access, number of releases, attack strength and metric. FL stochastic message quantization (P091), control-state privacy (P097), randomized communication mechanisms (P082), private-inference confidentiality (P112), and final training-record membership are distinct mathematical problems. Their privacy guarantees must not be transferred across settings.

Similarly, unlearning robustness (P133/P136/P151) is a crowded adjacent direction and uses different ground truth. A quantized model remembering “forgotten” content is not the same endpoint as membership of an ordinary training record. P151 explicitly studies LoRA merged before PTQ, so a generic LoRA-for-quantization-robust-unlearning claim is not novel.

## Relevant references

The list below carries corpus metadata and links; local-page citations above are the evidence locators. External metadata checks are not claimed by this batch.

- **P004** Martín Abadi; Andy Chu; Ian Goodfellow; H. Brendan McMahan; Ilya Mironov; Kunal Talwar; Li Zhang (2016). *Deep Learning with Differential Privacy*. [Source](https://doi.org/10.1145/2976749.2978318). DOI: 10.1145/2976749.2978318.

- **P016** Sara Hooker; Aaron Courville; Gregory Clark; Yann Dauphin; Andrea Frome (2019). *What Do Compressed Deep Neural Networks Forget?*. [Source](https://arxiv.org/abs/1911.05248). DOI: 10.48550/arxiv.1911.05248.

- **P019** Sara Hooker; Nyalleng Moorosi; Gregory Clark; Samy Bengio; Emily Denton (2020). *Characterising Bias in Compressed Models*. [Source](https://arxiv.org/abs/2010.03058). DOI: 10.48550/arxiv.2010.03058.

- **P034** Xuechen Li; Florian Tramèr; Percy Liang; Tatsunori Hashimoto (2021). *Large Language Models Can Be Strong Differentially Private Learners*. [Source](https://arxiv.org/abs/2110.05679). DOI: 10.48550/arxiv.2110.05679.

- **P040** Ashkan Yousefpour; Igor Shilov; Alexandre Sablayrolles; Davide Testuggine; Karthik Prasad; Mani Malek; John Nguyen; Sayan Ghosh; Akash Bharadwaj; Jessica Zhao; Graham Cormode; Ilya Mironov (2021). *Opacus: User-Friendly Differential Privacy Library in PyTorch*. [Source](https://arxiv.org/abs/2109.12298). DOI: 10.48550/arxiv.2109.12298.

- **P049** Nicholas Carlini; Steve Chien; Milad Nasr; Shuang Song; Andreas Terzis; Florian Tramèr (2022). *Membership Inference Attacks From First Principles*. [Source](https://doi.org/10.1109/sp46214.2022.9833649). DOI: 10.1109/sp46214.2022.9833649.

- **P055** Xiuying Wei; Ruihao Gong; Yuhang Li; Xianglong Liu; Fengwei Yu (2022). *QDrop: Randomly Dropping Quantization for Extremely Low-bit Post-Training Quantization*. [Source](https://arxiv.org/abs/2203.05740). DOI: 10.48550/arxiv.2203.05740.

- **P061** Vasisht Duddu; Antoine Boutet; Virat Shejwalkar (2022). *Towards privacy aware deep learning for embedded systems*. [Source](https://doi.org/10.1145/3477314.3507128). DOI: 10.1145/3477314.3507128.

- **P064** Weijia Shi; Anirudh Ajith; Mengzhou Xia; Yangsibo Huang; Daogao Liu; Terra Blevins; Danqi Chen; Luke Zettlemoyer (2023). *Detecting Pretraining Data from Large Language Models*. [Source](https://arxiv.org/abs/2310.16789). DOI: 10.48550/arxiv.2310.16789.

- **P070** Elias Frantar; Saleh Ashkboos; Torsten Hoefler; Dan Alistarh (2023). *OPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers*. [Source](https://openreview.net/forum?id=tcbBPnfwxS). DOI: 10.48550/arxiv.2210.17323.

- **P076** Matthew Jagielski; Milad Nasr; Katherine Lee; Christopher A. Choquette-Choo; Nicholas Carlini; Florian Tramer (2023). *Students Parrot Their Teachers: Membership Inference on Model Distillation*. [Source](https://proceedings.neurips.cc/paper_files/paper/2023/hash/8b07d224a643b02e7571e083578a86d2-Abstract-Conference.html). DOI: 10.52202/075280-1921.

- **P079** Jixing Li; Gang Chen; Min Jin; Wenyu Mao; Huaxiang Lu (2024). *AE-Qdrop: Towards Accurate and Efficient Low-Bit Post-Training Quantization for A Convolutional Neural Network*. [Source](https://doi.org/10.3390/electronics13030644). DOI: 10.3390/electronics13030644.

- **P085** Michael Duan; Anshuman Suri; Niloofar Mireshghallah; Sewon Min; Weijia Shi; Luke Zettlemoyer; Yulia Tsvetkov; Yejin Choi; David Evans; Hannaneh Hajishirzi (2024). *Do Membership Inference Attacks Work on Large Language Models?*. [Source](https://arxiv.org/abs/2402.07841). DOI: 10.48550/arxiv.2402.07841.

- **P094** Debeshee Das; Jie Zhang; Florian Tramèr (2025). *Blind Baselines Beat Membership Inference Attacks for Foundation Models*. [Source](https://doi.org/10.1109/spw67851.2025.00016). DOI: 10.1109/spw67851.2025.00016.

- **P100** Euodia Dodd; Nataša Krčo; Igor Shilov; Matthew Wicker; Yves-Alexandre de Montjoye (2025). *Estimating Model-Level Membership Inference Vulnerability Without Reference Models*. [Source](https://arxiv.org/abs/2510.19773). DOI: 10.48550/arxiv.2510.19773.

- **P103** Andrey V. Galichin; Mikhail Pautov; Alexey Zhavoronkin; Oleg Y. Rogov; Ivan Valer'evich Oseledets (2025). *GLiRA: Closed-Box Membership Inference Attack via Knowledge Distillation*. [Source](https://doi.org/10.1109/tifs.2025.3550068). DOI: 10.1109/tifs.2025.3550068.

- **P106** Ziqi Zhang; Ali Shahin Shamsabadi; Hanxiao Lu; Yifeng Cai; Hamed Haddadi (2025). *Membership and Memorization in LLM Knowledge Distillation*. [Source](https://doi.org/10.18653/v1/2025.emnlp-main.1015). DOI: 10.18653/v1/2025.emnlp-main.1015.

- **P118** Zhihao Zhu; Yang, Yi; Defu Lian (2025). *TDDBench: A Benchmark for Training data detection*. [Source](https://proceedings.iclr.cc/paper_files/paper/2025/hash/4db8a681ae1e58376dc6227978829063-Abstract-Conference.html). DOI: 10.48550/arxiv.2411.03363.

- **P121** Bing Liu; Wenjun Miao; Boyu Zhang; Qiankun Zhang; Bin Yuan; Jing Wang; Shenghao Liu; Xianjun Deng (2025). *Understanding the Unfairness in Network Quantization*. [Source](https://proceedings.mlr.press/v267/liu25au.html).

- **P124** Eric Aubinais; Philippe Formont; Pablo Piantanida; Élisabeth Gassiat (2026). *An Indicator of Membership Inference Security in Post-Training Quantized Models*. [Source](https://proceedings.mlr.press/v300/aubinais26a.html). DOI: 10.48550/arxiv.2502.06567.

- **P127** Na Li; Yansong Gao; Hongsheng Hu; Boyu Kuang; Anmin Fu (2026). *CompLeak: Deep Learning Model Compression Exacerbates Privacy Leakage*. [Source](https://www.usenix.org/conference/usenixsecurity26/presentation/li-na). DOI: 10.48550/arxiv.2507.16872.

- **P145** Ziyao Cui; Minxing Zhang; Jian Pei (2026). *On Membership Inference Attacks in Knowledge Distillation*. [Source](https://doi.org/10.1145/3820356.3820359). DOI: 10.1145/3820356.3820359.

- **P148** Manpinder Singh Panesar; Aman Kataria; Sita Rani; Aditi Kataria; Vikram Puri (2026). *On-Device Is Not Private: Measuring Membership Leakage in Lightweight Sensor Anomaly Detectors*. [Source](https://doi.org/10.3390/make8100320). DOI: 10.3390/make8100320.

- **P151** João Vitor Boer Abitante; Joana Meneguzzo Pasquali; Luan Fonseca Garcia; Ewerton de Oliveira; Thomas S. Paula; Rodrigo C. Barros; Lucas Silveira Kupssinskü (2026). *Quantization-Robust LLM Unlearning via Low-Rank Adaptation*. [Source](https://doi.org/10.1109/ijcnn69854.2026.11728780). DOI: 10.1109/ijcnn69854.2026.11728780.

- **P154** Najeeb Jebreel; Mona Khalil; David Sánchez; Josep Domingo‐Ferrer (2026). *Revisiting the LiRA Membership Inference Attack Under Realistic Assumptions*. [Source](https://doi.org/10.56553/popets-2026-0105). DOI: 10.56553/popets-2026-0105.

- **P160** Yuxiang Chen; Michael Beyer; Jun Zhu; Jianfei Chen (2026). *Why Does Post-Training Quantization Work?*. [Source](https://arxiv.org/abs/2609.11716). DOI: 10.48550/arxiv.2609.11716.

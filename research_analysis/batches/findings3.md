# Batch 3 evidence and prior-art audit

## Coverage and limitations

This batch contains 53 records. Each has one row in `research_analysis/tables/papers_batch3.csv`. Actual extracted full-text pages were inspected for 52 accessible papers; P060 had no accessible local full text. Most supporting papers received selected-page review of substantive methods, experiments, discussion or limitations. Exact PDF-page scopes appear in the CSV. This is **not an exhaustive reading of all pages or appendices**. Core quantization/privacy papers P063, P093, P144 and P153 received substantially broader main-text review. Numerical claims below were checked against the stated local pages, but experiments and mathematical proofs were not independently reproduced. Bibliographic metadata comes from the supplied corpus; author, DOI, venue and retraction status were not independently verified by this batch.

Page numbers are 1-based PDF pages derived from form-feed boundaries, not necessarily printed manuscript pages. An absence claim means not identified in the inspected text, not proven absence from the entire paper or literature. Graph structure is handled by the parent review; no graph-only summary supplied the findings below.

## High-priority evidence checks

| Claim or proposed novelty | Source evidence | Assessment |
|---|---|---|
| Quantization itself protects membership privacy | P063 pp4–13, P093 pp4–7 and P153 pp4–10 already study this directly. | Investigated, with conditional and method-dependent evidence; not a novel broad claim. |
| INT3 is unexplored | P030 Table 2 p7 evaluates W3A32; P081 Table 3 p6 evaluates INT3; P084 Table 2 p5 compares INT3/NF3; P138 Table 1 p6 reports W3A3. | False as a general novelty claim. A narrowly controlled membership result at INT3 may still be useful, but precision alone is incremental. |
| Quantization/privacy differences are mostly accuracy loss | P153 pp5–8 explicitly argues predictive accuracy alone is insufficient. Its DP/dropout utility plots use training accuracy (metrics p4, Fig6 p8). | Do not attribute this stronger conclusion to P153. Matched held-out utility remains a meaningful experimental control. |
| P093 and P153 directly contradict one another | P093 evaluates weight-only 4/2/1.58-bit PTQ; P153 includes weight-and-activation 2/4/6/8-bit PTQ/QAT, different attacks and operating FPRs. | Apparent tension warrants reconciliation; it is not a clean controlled contradiction. |
| Precision matching has been adequately tested | P063 p9 explicitly attacks quantized targets with full-precision shadows and acknowledges mismatch. P156 p12 shows surrogate architecture mismatch can sometimes improve attacks. | Test a crossed target/reference precision design and report the strongest held-out attack. Do not assume matching must win. |
| Calibration composition or calibration overfitting is novel | P144 pp6–9 varies Enron/WikiText/canary calibration content. P114 pp6–9 explicitly regularizes calibration overfitting. | Already investigated. Calibration-set membership inference is a narrower, distinct question. |
| Existing training-membership experiments isolate calibration leakage | P093 p4 selects all 1024 calibration examples from the training set. | Training and calibration membership are confounded/nested; a factorial inclusion design is justified. |
| Quantization changes rare-token margins is a new mechanism | P144 pp6–7 already analyzes rare-token logit margins and argmax flips; P150 studies margin-based unlearning that survives quantization. | Generic margin explanation is prior art. A new causal mechanism must predict something beyond these analyses. |
| Subgroup privacy or memorization strata are unexplored | P039 studies group-aware membership risk; P024 individual risk; P027 memorization/influence; P096 p7 memorization-stratified LiRA; P075 p7 group-conditional false-positive control. | Broad novelty is false. Quantization-specific risk redistribution with prespecified group inference may be a narrower hypothesis. |
| DP plus quantization is new | P090 randomized quantized private training; P132 dynamic private quantization scheduling; P153 DP-SGD epsilon1/5 plus quantization comparisons. | Not novel broadly. New accounting or utility results must distinguish these settings. |
| MIA in P147 supports membership claims | P147 studies model inversion, including biometric reconstruction. | Do not conflate the acronym or endpoints. |
| Extraction collapse implies membership protection | P126 and P144 measure extraction; P102 p10 finds high membership scores without appreciable suffix extraction. | Different privacy endpoints require separate reporting. |

## Source-specific methodological cautions

- **P063 (Famili and Lao):** p9 uses a full-precision shadow against a quantized target. Tables 3 and 5 give different apparent ResNet-20 attack accuracies: FP 72.30% versus 67.54%, and 4-bit 69.50% versus 53.59%. Resolve setting differences or reproduce before treating either as a single settled defense effect.
- **P093:** CIFAR-100 AdaRound at 1.58 bits reports TPR .0031 versus FP .3765 at 0.1% FPR; this is a 99.2% relative reduction, not a universal result. CIFAR-10 4-bit AdaRound gives .0790 versus FP .0776. Low-bit classification losses vary strongly by quantizer. Seed counts differ among experiments; do not attach one count to the whole paper.
- **P153:** Table V p10 gives CIFAR-100 RMIA TPR at 1% FPR 51.8% FP and 44.3% AdaRound at 4 bits. It does not test INT3 in its listed bit sweep. Its DP comparison already exists, but its utility axis is training accuracy.
- **P144:** primary Llama-1B results use five seeds; larger examples may use one. Zero observed AWQ extraction has a nonzero upper confidence bound. In-distribution Min-K AUROC .22 can become .78 under score inversion; an approximate single-shadow LiRA result is not a strong privacy certificate. Calibration content sweeps are not calibration-membership experiments.
- **P075:** the surrounding prose describes TPR but Table 1 p9 is explicitly labeled precision. The value 99.64% at 0.1% FPR is precision, not TPR. This source also establishes group-conditional quantile calibration under its theoretical assumptions.
- **P117 versus P108:** moderate MIMIR deduplication preserves near-chance bag-of-words behavior in most domains, but aggressive deduplication and GitHub can introduce substantial shift. P117 Table IV finds Min-K%++ near chance on randomized non-GitHub subsets. This is a benchmark/protocol warning, not proof the attack is useless in fine-tuning.
- **P102:** AUROC, low-FPR TPR and per-example stability can disagree. The observed performance ceiling in tested models is empirical, not a universal upper bound on all future attacks.
- **P159:** repeated selection of a random split until bag-of-words AUROC <.51 does not prove distributional identity. Correlations combine related epochs/configurations; method-specific learning rates are confounded. Only 250 nonmembers cannot directly resolve 0.1% FPR.
- **P099:** useful communication results are evaluated at epsilon 10,000 or 1,000,000. Do not equate this with strong DP protection at ordinary budgets; the paper selects the best test-accuracy round and uses one fixed random seed.
- **P147:** exclusion of gradient-based inversion attacks because gradients are unavailable does not rule out adaptive white-box approximations. It is inversion, not membership.
- **P150:** loss signs and alpha descriptions vary across the inspected method pages; the stated FP32-to-4-bit compression factor needs clarification. Treat claimed guarantees as unverified, while the quantization/unlearning interaction is concrete prior art.
- **P135:** distinguish exact label deletion (QSS-L) from instance deletion (QSS-E); deleting schema-training points forces rebuilding. This is quantized sufficient statistics, not neural weight PTQ.

## Evidence-backed candidate tests for the parent proposal

These are reviewer interpretations and hypotheses, not verified novelty claims:

1. Cross target/reference precision while keeping target checkpoint, data split and attack-development budget fixed. Compare matched and mismatched references on independent attack-validation data; report both score direction choices if selected before final evaluation. This addresses the concrete P063 mismatch and remains distinct from generic difficulty calibration in P051.
2. Randomize training inclusion and calibration inclusion separately. Define four strata and ensure calibration size, class composition and reconstruction steps are balanced. Use separate attacks for training membership and calibration membership. P093 provides the confounding motivation; P114 provides an overfitting mechanism; P144 is the composition prior art.
3. Measure privacy changes at matched **held-out** utility and prespecified subgroup sizes, not training accuracy alone. Compare low-FPR risk, NLL and subgroup utility, with uncertainty controlled for multiple groups. P024 and P075 establish major parts of the evaluation methodology already; the quantization-specific combination needs a sharper contribution.
4. If considering paired released precisions, specify exactly which releases the attacker receives. If FP weights are public and quantization is deterministic, quantized outputs are computationally recoverable and provide no new information in the unrestricted-information sense. A multiple-release empirical risk study can still matter for restricted APIs or independently calibrated quantizers, but this is not automatically a new information-theoretic leakage channel.

## References for the checks above

- **P063**: Azadeh Famili; Yingjie Lao (2023). *Deep Neural Network Quantization Framework for Effective Defense against Membership Inference Attacks*. DOI: 10.3390/s23187722. https://doi.org/10.3390/s23187722
- **P093**: Chenxiang Zhang; Tongxi Qu; Zhong Li; Tian Zhang; Jun Pang; Sjouke Mauw (2025). *Bits for Privacy: Evaluating Post-Training Quantization via Membership Inference*. DOI: 10.1109/trustcom66490.2025.00099. https://doi.org/10.1109/Trustcom66490.2025.00099
- **P153**: Jie Fu; Ren Li; Wendy Hui Wang (2026). *Revisiting Privacy Risks in Quantized Deep Neural Networks*. DOI: 10.48550/arxiv.2610.37488. https://arxiv.org/abs/2610.37488
- **P144**: Cristhian Kapelinski; Diego Kreutz (2026). *Not All 4-bit Quantizers Are Equal: Deployment-Time Mitigation of PII Leakage in Fine-Tuned Small Language Models*. DOI: 10.5753/sbseg.2026.28064. https://doi.org/10.5753/sbseg.2026.28064
- **P030**: Yuhang Li; Ruihao Gong; Xu Tan; Yang Yang; Peng Hu; Qi Zhang; Fengwei Yu; Wei Wang; Shi Gu (2021). *BRECQ: Pushing the Limit of Post-Training Quantization by Block Reconstruction*. DOI: 10.48550/arxiv.2102.05426. https://arxiv.org/abs/2102.05426
- **P081**: Junhan Kim; Ho-young Kim; Eulrang Cho; Chungman Lee; Joonyoung Kim; Yongkweon Jeon (2024). *BoA: Attention-aware Post-training Quantization without Backpropagation*. DOI: 10.48550/arxiv.2406.13474. https://arxiv.org/abs/2406.13474
- **P084**: Yingsong Luo; Ling Chen (2024). *DAQ: Density-Aware Post-Training Weight-Only Quantization For LLMs*. DOI: 10.48550/arxiv.2410.12187. https://arxiv.org/abs/2410.12187
- **P138**: Peilin Sun; Guang Liang; Jin Tong; Jianxin Wu (2026). *GLF-Q: Global-Local Feature-based Quantization for Vision Transformers*. DOI: 10.48550/arxiv.2609.34564. https://arxiv.org/abs/2609.34564
- **P114**: Yamato Arai; Yuma Ichikawa (2025). *Quantization Error Propagation: Revisiting Layer-Wise Post-Training Quantization*. DOI: 10.52202/085713-5080. https://doi.org/10.52202/085713-5080
- **P039**: Hongyan Chang; Reza Shokri (2021). *On the Privacy Risks of Algorithmic Fairness*. DOI: 10.1109/eurosp51992.2021.00028. https://doi.org/10.1109/eurosp51992.2021.00028
- **P054**: Cuong Tran; Ferdinando Fioretto; Jung-Eun Kim; Rakshit Naidu (2022). *Pruning Has a Disparate Impact on Model Accuracy*. DOI: 10.52202/068431-1283. https://doi.org/10.52202/068431-1283
- **P096**: Jing Shang; Jian Wang; Kailun Wang; Jiqiang Liu; Nan Jiang; Md Armanuzzaman; Ziming Zhao (2025). *Defending Against Membership Inference Attacks on Iteratively Pruned Deep Neural Networks*. DOI: 10.14722/ndss.2025.240090. https://doi.org/10.14722/ndss.2025.240090
- **P075**: Martín Bertrán; Shuai Tang; Aaron Roth; Michael J. Kearns; Jamie Morgenstern; Steven Wu (2023). *Scalable Membership Inference Attacks via Quantile Regression*. DOI: 10.52202/075280-0016. https://doi.org/10.52202/075280-0016
- **P024**: Liwei Song; Prateek Mittal (2020). *Systematic Evaluation of Privacy Risks of Machine Learning Models*. DOI: 10.48550/arxiv.2003.10595. http://arxiv.org/abs/2003.10595
- **P051**: Lauren Watson; Chuan Guo; Graham Cormode; Alexandre Sablayrolles (2022). *On the Importance of Difficulty Calibration in Membership Inference Attacks*. DOI: 10.48550/arxiv.2111.08440. https://openreview.net/forum?id=3eIrli0TwQ
- **P132**: Yubo Gao; Renbo Tu; Gennady Pekhimenko; Nandita Vijaykumar (2026). *DPQuant: Efficient and Private Model Training via Dynamic Quantization Scheduling*. DOI: 10.48550/arxiv.2509.03472. https://proceedings.iclr.cc/paper_files/paper/2026/hash/fe74409636510531ef184369f029d99f-Abstract-Conference.html
- **P090**: Ce Feng; Parv Venkitasubramaniam (2024). *RQP-SGD: Differential Private Machine Learning through Noisy SGD and Randomized Quantization*. DOI: 10.48550/arxiv.2402.06606. https://arxiv.org/abs/2402.06606
- **P147**: Rongke Liu; Youwen Zhu (2026). *On the Relationship between Model Quantization and Model Inversion Attacks*. DOI: 10.48550/arxiv.2610.00382. https://arxiv.org/abs/2610.00382
- **P150**: Himanshu Mishra; Kanwal Mehreen (2026). *QUAIL: Quantization Aware Unlearning for Mitigating Misinformation in LLMs*. DOI: 10.48550/arxiv.2601.15538. https://arxiv.org/abs/2601.15538
- **P126**: Akshay Sasi (2026). *Bits and Memories: Measuring Verbatim Extraction Across LLM Quantization*. DOI: 10.48550/arxiv.2607.25451. https://arxiv.org/abs/2607.25451
- **P117**: Matthieu Meeus; Igor Shilov; Shubham Jain; Manuel Faysse; Marek Rei; Yves-Alexandre de Montjoye (2025). *SoK: Membership Inference Attacks on LLMs are Rushing Nowhere (and How to Fix It)*. DOI: 10.1109/satml64287.2025.00028. https://doi.org/10.1109/SATML64287.2025.00028
- **P102**: Jamie Hayes; Ilia Shumailov; Christopher A. Choquette-Choo; Matthew Jagielski; George Kaissis; Milad Nasr; Sahra Ghalebikesabi; Meenatchi Sundaram Mutu Selva Annamalai; Niloofar Mireshghallah; Igor Shilov; Matthieu Meeus; Yves-Alexandre de Montjoye; Katherine Lee; Franziska Boenisch; Adam Dziedzic; A. Feder Cooper (2025). *Exploring the limits of strong membership inference attacks on large language models*. DOI: 10.48550/arxiv.2505.18773. https://arxiv.org/abs/2505.18773
- **P108**: Jingyang Zhang; Jingwei Sun; Eric Yeats; Ouyang, Yang; Martin Kuo; Jianyi Zhang; Yang, Hao; Li, Hai (2025). *Min-K%++: Improved Baseline for Pre-Training Data Detection from Large Language Models*. DOI: 10.13140/rg.2.2.16234.12485. https://proceedings.iclr.cc/paper_files/paper/2025/hash/a2e3b4132ab2e0b7a21e6e75da7f91a9-Abstract-Conference.html
- **P159**: Jean Die (as printed on thesis title page) (2026). *When do membership inference attacks succeed? An empirical study of overfitting in fine-tuned Large Language Models (LLMs)*. DOI: not available. https://hdl.handle.net/2117/460646
- **P156**: Cristina Pêra; Tânia Carvalho; Maxime Cordy; Luís Antunes (2026). *SoK: Challenges in Tabular Membership Inference Attacks*. DOI: 10.48550/arxiv.2601.15874. https://arxiv.org/abs/2601.15874
- **P060**: Charles Kowalski; Azadeh Famili; Yingjie Lao (2022). *Towards Model Quantization on the Resilience Against Membership Inference Attacks*. DOI: 10.1109/icip46576.2022.9897681. https://doi.org/10.1109/icip46576.2022.9897681


## Supplemental extraction and bounded completion audit

The comparison table now contains 53 unique records and 20 fields, with no remaining “not extracted” or “not identified” placeholders in models, results, author limitations or future work. This does not convert selected-page review into exhaustive reading. When a checked conclusion contains no future agenda, the cell explicitly names that checked boundary; P060 remains unavailable. Additional source sections were read for methods, architecture tables, numerical results, discussion and limitations. Read scopes in the CSV are authoritative.

Notable supplemental evidence:

- **P033**, PDF5–6,14: explicit image/tabular target and attack architectures; label-only combined attacks retain 89.2% accuracy under MemGuard in the stated CIFAR100 setting while the confidence attack falls to chance. These are setup-specific attack accuracies, not low-FPR guarantees.
- **P036**, PDF7–8: DMP explicitly tests reference-data membership (X_ref) using BL/NN/NSH. This is prior art against broad auxiliary-data membership novelty. Its quoted Table5 DP comparator uses epsilon198.5, so its utility advantage is not evidence of strong-DP equivalence. Stronger adaptive attacks are explicit future work.
- **P069**, PDF6,9–10: MoPe410M AUROC .650 versus loss .513; at12B .516 versus .525. Exact effect sizes do not support uniform superiority across scales. White-box access, limited family/noise choices and perturbation cost are explicit limitations.
- **P072**, PDF26–30: single-run white-box lower bounds .7/1.2/1.8/3.5 at nominal epsilon1/2/4/8 (delta1e-5); black-box canaries are weaker. Tightness, correlated privacy losses and abstention/confidence trade-offs are discussed.
- **P099**, PDF4,14: CIFAR10 VGG7 (300K), MNIST two-layer CNN (1.6M); the reported MNIST split is noncanonical and must not be silently replaced.
- **P126**, PDF7: only English Pythia through1B, greedy extraction and already-memorized samples; larger families, probabilistic decoding, activation quantization and QAT are explicit future directions.
- **P129**, PDF2,6: exact two-convolution MNIST and four-convolution CIFAR10 architectures are now extracted.
- **P132**, PDF10: 1.75–2.21x speedup is estimated under an assumed FP4 operation-cost model, not directly measured FP4 hardware runtime.
- **P147**, PDF17: flexible precision uses floating-point quantize–dequantize simulation; offline workflow time and ideal weight-payload estimates do not establish native low-bit inference latency.
- **P150**, PDF9–11: explicit sensitivity, scope, overhead, global-margin and missing-theory limitations; adaptive margins, advanced quantizers, larger models and formal bounds are future work. Reference[12] has a literal “[Author] et al.” placeholder, adding to noted source-quality concerns. Do not treat its mathematical claims as independently certified.
- **P012**: published NeurIPS metadata lists Bagdasaryan, Poursaeed and Shmatikov, whereas the local preprint title page lists Bagdasaryan and Shmatikov. The CSV uses published authors with an explicit version note. **P159** uses Jean Die as printed on the cover, rather than treating the catalog string as multiple authors.

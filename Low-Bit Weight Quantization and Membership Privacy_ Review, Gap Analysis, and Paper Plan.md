# Does Low-Bit Weight Quantization Protect or Leak Membership Privacy? A PRISMA-Style Review, Gap Analysis, and 6-Page Paper Plan (QPAIN 2027)

**Bottom line:** the strongest current evidence (LiRA/RMIA, TPR at low FPR) says INT8 weight quantization does essentially nothing to membership leakage, 4-bit changes it little and in a way that depends on architecture, and large reductions show up only at around 2 bits or below, where accuracy also falls. "Quantization protects privacy" is therefore mostly an accuracy-loss effect, not a defence. Nobody has yet measured INT3, which sits between the 4-bit and 2-bit regimes, or how quantization redistributes per-sample and per-subgroup vulnerability, or how it compares with DP-SGD at matched utility. Your study can fill all three.

## TL;DR

- **Direction of effect (RQ1/RQ6):** Two strong-attack studies agree. Zhang et al. (arXiv 2512.15335; LiRA with 64 shadow models, TPR@0.1% FPR) find 4-bit PTQ leaks about as much as full precision. At 1.58 bits they report what they call "up to an order of magnitude reduction in membership inference vulnerability" (99.2% lower TPR@0.1% FPR for AdaRound on CIFAR-100), with an accuracy cost. Fu et al. (arXiv 2610.37488; 8 attacks, 6 quantizers) find 8-bit has "virtually no effect" and 4-bit gives "only limited and method-dependent improvements". At 2 bits, attack accuracy falls to nearly random guessing while classification accuracy drops by as much as 95%. Earlier "quantization defends" claims (Kowalski et al. ICIP 2022; Famili & Lao, Sensors 2023) rest on attack accuracy, precision and F1 with weak attacks, so they are weak evidence.
- **Your gap (high confidence):** No published study combines (i) 3-bit weight PTQ, (ii) LiRA/RMIA at TPR@≤0.1% FPR, (iii) per-sample and per-subgroup disparity, (iv) a DP-SGD comparison at equal utility, (v) a fine-tuned NLP classifier, and (vi) a rounding-to-margin argument. Also unreported: matched (quantized) versus mismatched (full-precision) reference models, and leakage of PTQ calibration samples.
- **Expected result and headline:** Expect a null at INT8, a small, architecture-dependent drop at INT4, and a knee at INT3 where average leakage falls but tail and minority members stay exposed. The most publishable surprises would be: at equal accuracy, quantization buys no more privacy than early stopping or DP-SGD; or an FP-vs-INT3 differencing attack recovers the leakage that quantization appeared to remove. Both are cheap within your roughly 900 T4 GPU-hours.

## Key Findings

1. **Strong-attack evidence on quantization is recent and small.** The whole literature consists of:
   - Zhang et al. (arXiv v1 December 2025; cited by Fu et al. as IEEE TrustCom 2025);
   - Fu et al. (arXiv preprint, October 2026);
   - one theoretical paper (Aubinais et al.);
   - one compression-differencing attack (CompLeak; cited by Fu et al. as USENIX Security 2026);
   - a few LLM studies;
   - an earlier compression-specific attack: Jin, Lou & Gao, "Membership inference attacks against compression models", Computing 105(11):2419–2442, 2023.

   All of the core evidence is from 2025–2026.
2. **Direction depends on metric and bit-width, not on whether you quantize.** Weak attacks with accuracy metrics report protection at 4–8 bits. Strong attacks at low FPR report protection only at ≤2 bits.
3. **Compression hurts the tail in accuracy.** Hooker et al. (pruning, quantization), Liu et al. (ICML 2025, quantization) and Tran et al. (pruning) show that minority and atypical samples lose the most accuracy.\[1\]\[2\] Nobody has tested whether they also gain or lose the most *privacy*.
4. **Distillation and pruning are not privacy defences under strong attacks.** Jagielski et al. (NeurIPS 2023) show students "parrot" teacher membership.\[3\] Yuan & Zhang (USENIX Security 2022) show pruning with retraining can increase leakage.
5. **Deterministic PTQ cannot give formal DP.** Randomized quantization can, but only with extra randomization: random level subsampling plus randomized rounding (RQM).\[4\]
6. **The edge and photonic hook is real.** Noise limits analog photonic hardware to "typically 2–4 bits" of resolution (AQ-PANN, Neural Computing and Applications 2026, DOI 10.1007/s00521-026-11984-6), which is exactly your INT3–INT4 range.

## Part A — Systematic Search Protocol and PRISMA Report

**What was actually executed (transparency statement).** I ran 18 web-search queries through a general academic-indexing search engine. I followed up with full-text fetches of the core papers (Fu et al. 2026, Zhang et al. 2025, CompLeak, Kapelinski & Kreutz 2026) and backward snowballing through their reference lists. A sub-search focused on DP-SGD baselines. I could not query IEEE Xplore, ACM DL, Scopus, Web of Science or DBLP directly, so **per-database hit counts were not obtained** and must not be reported as such in the paper. Re-run the strings below in each database before submission and record the counts there.

**Boolean strings (to re-run per database; counts in this session = web records, not database hits):**
- Core A∧B: ("membership inference" OR MIA OR "privacy leakage" OR memorization OR "privacy auditing") AND (quantiz* OR "low-bit" OR INT8 OR INT4 OR "4-bit" OR "3-bit" OR binarized OR pruning OR distillation OR "model compression")
- A∧B∧E: core AND (disparate OR subgroup OR minority OR "long tail" OR atypical OR fairness OR "privacy onion")
- A∧B∧D and B∧D: core AND ("differential privacy" OR DP-SGD OR "stochastic rounding" OR "randomized quantization"); and quantiz* AND ("differential privacy" OR DP-SGD)
- A∧C: ("membership inference") AND (LiRA OR RMIA OR "likelihood ratio" OR "shadow model" OR "reference model" OR "label-only" OR "white-box" OR "gradient norm")
- Venue hook: (edge OR on-device OR IoT OR photonic) AND A AND B
- Dedicated 2024/2025/2026 passes: core string restricted by year. These surfaced every quantization×MIA paper in the evidence table.

**PRISMA 2020 flow (approximate; reconstructed from the session log):**
- Identification: about 160 records from 18 queries, plus about 60 from reference lists of 6 fetched papers.
- Duplicates and non-scholarly aggregator pages removed: about 70.
- Screened on title/abstract: about 150. Excluded about 85: off-topic, non-membership attacks, or FL communication-quantization papers (about 8, moved to a side bucket).
- Assessed in full text or detailed abstract: about 65. Excluded about 18: metadata could not be verified, or duplicate versions.
- Included in the synthesis: about 47, of which 12 are core quantization/compression × privacy studies.

**Recall check on the seed set.** The searches surfaced these directly:
- Kowalski et al., Famili & Lao, Wang et al., Yuan & Zhang, Jagielski et al. 2023, Hooker et al. 2019/2020, Duan et al., Zarifzadeh et al., Carlini et al. 2022.
- The DP sub-search also found De et al., Opacus and Tran et al.

Seeds seen only in fetched papers' reference lists, so details still need checking before camera-ready:
- Shokri et al. (IEEE S&P 2017, pp. 3–18), Yeom et al. (CSF 2018, pp. 268–282), Ye et al. (CCS 2022), Abadi et al. (CCS 2016), Jagielski–Ullman–Oprea (NeurIPS 2020, vol. 33, pp. 22205–22216).
- Bertran et al. (NeurIPS 2023), Nasr et al. 2019, Song & Mittal 2021, Long et al., Shi et al. (Min-K%), Carlini et al. 2021 (extraction), Meeus et al. SoK (SaTML 2025, pp. 385–401).

Not re-verified in this session (keep your seed details, but check each one): Salem et al., Sablayrolles et al., Choquette-Choo et al., Watson et al., Mireshghallah et al., Feldman 2020, Feldman & Zhang 2020, Carlini et al. 2022 (privacy onion), Kulynych et al., Bagdasaryan et al., Nasr et al. 2021, Steinke et al. 2023, Jacob et al., Nagel et al. (white paper, AdaRound), Gholami et al., Frantar et al. (GPTQ).

**Corrections to the seed list:**
- Wang et al., "Against Membership Inference Attack: Pruning is All You Need", is confirmed as **IJCAI 2021, pp. 3141–3147, DOI 10.24963/ijcai.2021/432**.\[5\]
- Jagielski et al. 2023: the NeurIPS version lists six authors including Tramèr; arXiv v1 (2303.03446) lists five.\[3\]\[6\]
- De et al. (arXiv 2204.13650) has **no from-scratch CIFAR-100 results**. Its CIFAR-100 numbers are ImageNet-32-pretrained fine-tuning.\[7\]\[8\]
- The Famili quantization defence is a two-paper line: Kowalski, Famili & Lao (ICIP 2022, pp. 3646–3650) and Famili & Lao (Sensors 23(18):7722, 2023, DOI 10.3390/s23187722).\[9\]
- Aubinais et al. (arXiv 2502.06567) appears to have been retitled "An Indicator of Membership Inference Security in Post-Training Quantized Models" and listed as TMLR-accepted.\[10\] Confirm this on OpenReview.

**Important papers not in the seed list (the most valuable additions):**
- Fu, Li & Wang, "Revisiting Privacy Risks in Quantized Deep Neural Networks" (arXiv 2610.37488, 2026).\[11\] The closest competitor.
- Zhang, Qu, Li, Zhang, Pang & Mauw, "Bits for Privacy: Evaluating Post-Training Quantization via Membership Inference" (arXiv 2512.15335).\[12\]
- Aubinais, Formont, Piantanida & Gassiat (arXiv 2502.06567).\[13\]
- N. Li, Y. Gao, H. Hu, B. Kuang & A. Fu, "CompLeak: Deep Learning Model Compression Exacerbates Privacy Leakage" (arXiv 2507.16872; cited by Fu et al. as USENIX Security 2026). Already contains an FP+compressed pairing attack.
- Haque, Yang, Yang & Xu, "How Quantization Impacts Privacy Risk on LLMs for Code?" (AIware 2025; arXiv 2508.00128).\[14\]\[15\]
- Kapelinski & Kreutz, "Not All 4-bit Quantizers Are Equal" (arXiv 2609.25014).\[16\]
- "Bits and Memories: Measuring Verbatim Extraction Across LLM Quantization" (arXiv 2607.25451).\[17\]
- Liu et al., "Understanding the Unfairness in Network Quantization" (ICML 2025, PMLR 267:39106–39125).\[18\]
- "Explaining How Quantization Disparately Skews a Model" (arXiv 2509.07222).\[19\]
- Gao et al., DPQuant (arXiv 2509.03472).\[20\]
- Youn et al., Randomized Quantization Mechanism (arXiv 2306.11913).\[21\]
- RQP-SGD (arXiv 2402.06606; AAAI PPAI workshop).\[22\]
- Hayes et al., "Exploring the limits of strong membership inference attacks on large language models" (arXiv 2505.18773).\[23\]
- "Revisiting the LiRA Membership Inference Attack Under Realistic Assumptions" (PoPETs 2026; arXiv 2603.07567).\[24\]
- "Towards Privacy Aware Deep Learning for Embedded Systems" (GECKO; arXiv 2010.00912; authors and venue UNVERIFIED).\[25\]

**Side bucket (excluded from the main synthesis):** FL gradient-quantization DP papers (e.g., QMGeo, arXiv 2312.05761).\[26\] They inform the theory of randomized quantization but do not measure MIA on a final quantized model.

## Part B — Thematic Review

### B1. Threat model and taxonomy
- Black-box attacks use scores (loss or confidence: LOSS, entropy, modified entropy) or labels only.
- White-box attacks use gradients and weights. Fu et al. use WB-S/WB-P features: true-class softmax plus the ℓ2 norm of the last-layer gradient.\[11\]
- Population attacks train a meta-classifier on shadow outputs (C-MIA, ML-Leaks, SAMIA). Per-example attacks fit IN/OUT score distributions per sample (LiRA) or use pairwise likelihood ratios against population samples (RMIA).\[11\]\[27\]
- Online LiRA trains IN and OUT reference models. Offline LiRA trains only OUT models and loses at most about 20% TPR at 0.1% FPR on CIFAR-10 (Carlini et al.).\[28\]

**Deployment-specific question.** If the adversary sees only the quantized model, standard attacks apply. If they also see the FP model, which is common when an FP checkpoint and an INT4 edge build are both distributed, CompLeak shows that pairing posteriors from the original and compressed models raises attack accuracy beyond either model alone. Example: 60% against FP VGG16 on Mini-ImageNet, 55% against the 90%-pruned model, higher when combined.\[29\] Its evaluation uses meta-classifiers and accuracy, not LiRA at low FPR, so a low-FPR differencing attack is still open.

### B2. Evaluation standards
- **TPR at low FPR is the standard.** Carlini et al. (IEEE S&P 2022) showed that average-case accuracy and AUC hide whether any member can be confidently identified, and that most prior attacks fail at low FPR. Online LiRA reached 8.4% TPR@0.1% FPR on CIFAR-10 with 256 shadow models; the offline variant reached 7.1%.\[30\]
- **Number of reference models.** Returns diminish beyond 64, and performance degrades quickly below that unless per-example variances are replaced by a global variance.\[28\]
- **Few-model alternatives.** RMIA (Zarifzadeh et al., ICML 2024) beats LiRA with 1–2 reference models: at least 24% higher AUC with one model, and 2–4× higher TPR at low FPR.\[31\]\[32\]\[33\]\[34\] Hayes et al. (2025) find LiRA wins again with more than 16 IN references, and RMIA wins at 4–16.\[23\]\[35\] Use RMIA as the cheap fallback and many-model LiRA as the headline attack.
- **Instability.** The PoPETs 2026 LiRA re-evaluation reports large run-to-run variance at very low FPR.\[24\]\[36\] Report confidence intervals and multiple target models.
- **Reporting checklist:** log-scale ROC; TPR at 1%, 0.1% and (if N allows) 0.01% FPR; number of reference models and whether they are online or offline; whether reference models match the target's precision; member/non-member counts; seeds; target accuracy.

### B3. Memorization and the long tail
- Feldman's long-tail theory and the Feldman–Zhang leave-out memorization estimator explain why rare, atypical examples are memorized and most exposed.
- The privacy onion effect: removing the most vulnerable layer exposes the next layer.
- Per-sample difficulty can be estimated from the LiRA reference pool itself: mem(x) ≈ P(correct | x∈train) − P(correct | x∉train). This costs nothing extra in your design. Loss-trajectory signals (Liu et al., CCS 2022) give another axis.\[37\]

### B4. Compression and privacy (core)

**Quantization.**
- *Weak-attack evidence.*
  - Kowalski et al. (ICIP 2022): DoReFa-Net QAT, attack accuracy, precision and F1.\[38\]
  - Famili & Lao (Sensors 2023): a QAT framework designed to resist MIA. They report up to 14% lower attack accuracy and 37% lower overall "TPR" (recall, not TPR at fixed low FPR) on CIFAR-10 ResNet.\[39\]
  - GECKO (arXiv 2010.00912): quantization shows "high resistance", and pruning plus retraining increases leakage.\[25\]
  - All of these use shadow-classifier attacks and accuracy-type metrics, so they are weak evidence.
- *Strong-attack evidence.*
  - **Zhang et al. (2025)**:
    - Setup: AdaRound, BRECQ and OBC at 4, 2 and 1.58 bits; weight-only per-channel; ResNet-18 on CIFAR-10/100 and TinyImageNet; 64 shadow models; online and offline (fixed-variance) LiRA; 10 seeds.\[12\]
    - FP leakage is high: TPR@0.1% FPR of 37.65% (CIFAR-100) and 53.04% (TinyImageNet).\[12\]
    - 4-bit is comparable to FP, and sometimes higher: 0.0790 vs 0.0776 on CIFAR-10 with AdaRound.\[12\]
    - AdaRound 2-bit on CIFAR-100 still gives 0.2196. AdaRound 1.58-bit falls to 0.0031 (online), a 99.2% reduction, at 62.35% vs 70.22% accuracy.\[12\]
    - On TinyImageNet at 2 bits, online LiRA keeps 0.1311 (OBC) while offline drops near zero, so the measured "protection" depends on attack strength.\[12\]
  - **Fu et al. (2026)**:
    - Setup: 8 attacks; PQ, AdaRound, QDrop (PTQ), PACT, BSQ, HAWQ (QAT); weights and activations both quantized at b ∈ {2,4,6,8}; CIFAR-100, CINIC-10, Location, Texas.\[11\]
    - Result: 8-bit has "virtually no effect" and 4-bit gives "only limited and method-dependent improvements". 2-bit reduces attack accuracy to nearly random guessing, with classification accuracy dropping by as much as 95%.
    - At 4 bits, ResNet-18/CIFAR-100 RMIA attack accuracy goes from 87.1% (FP) to 82.5% (PQ). MobileNetV2/CINIC-10 collapses from 77.8% to 53.4%, showing architecture dependence.\[11\]
    - Limitations: headline numbers are attack accuracy, and weights and activations are quantized together. TPR@1% FPR appears only in appendix Table V: for ResNet-18/CIFAR-100 it goes from 51.80% (FP) to 42.60% (4-bit PQ) for RMIA, and from 82.36% to 69.18% for WB-P.
- *Theory.* **Aubinais et al.** show that the asymptotic membership-inference security of a PTQ procedure is governed by the distribution of the quantized models' per-sample losses, not by bit count.\[40\]\[41\] They analyse simplified quantizers.\[11\]

**Pruning.** Wang et al. (IJCAI 2021) report up to 13.6% lower attack accuracy with MIA-aware pruning, using a weak attack and accuracy metric.\[42\] Yuan & Zhang (USENIX Security 2022) find pruning with fine-tuning can *increase* leakage and propose a pruning-specific attack and defence. CompLeak finds highly pruned models leak slightly less on their own but more when paired with the original.\[29\]

**Distillation.** Jagielski et al. (NeurIPS 2023) show distillation gives limited protection: membership of teacher data leaks through student queries even when no training points are queried.\[3\]

**Do "quantization protects" claims survive strong attacks?** Mostly no at deployment bit-widths (INT8/INT4). They survive only at ≤2 bits, which is a regime of real accuracy loss. Both strong-attack studies attribute the gains to reduced capacity and overfitting.\[11\] Fu et al. explicitly say changes in model performance alone do not explain the architecture differences, and they point to reshaped posterior distributions.\[11\]\[43\]

### B5. Compression and the tail / fairness
- Hooker et al. (2019) define Pruning Identified Exemplars (PIEs), where compressed and dense model populations disagree. Quantization did less disparate harm than pruning, though int8 still significantly shifted recall on 119 ImageNet classes.\[44\]\[45\]
- Hooker et al. (2020) show compression amplifies disparate treatment of underrepresented CelebA subgroups (Compression Identified Exemplars, CIEs).\[1\]\[46\]
- Liu et al. (ICML 2025) tie quantization unfairness to group-wise gradient norms and Hessian trace, both larger for under-represented groups. They find **QAT is less fair than PTQ** even though it is more accurate.\[47\]\[48\]
- arXiv 2509.07222 traces PTQ disparity to lower-variance logits and higher loss for minority groups, with an "int2 cliff".\[19\]\[49\]
- Tran et al. (arXiv 2205.13574) attribute pruning disparity to gradient norms and distance to the decision boundary.\[50\]

**Link to vulnerability (conjecture):** the same samples that lose accuracy are those with large gradients and curvature, so quantization should move their scores most. Whether that lowers their membership signal (scores pulled toward non-member values) or raises it (in differencing attacks) has not been measured.

### B6. Theory: rounding error → margin → membership signal

**Established ingredients:**
- (E1) Round-to-nearest PTQ with per-channel step s_b ≈ range/(2^b−1) gives |δ_i| ≤ s_b/2. Going from INT8 to INT4 enlarges the step 17× (255/15); INT3 enlarges it about 36× (255/7).
- (E2) A Taylor expansion of the margin m_x(θ) = z_y − max_{j≠y} z_j gives Δm ≈ g_xᵀδ + ½δᵀH_xδ. The worst case is |g_xᵀδ| ≤ (s_b/2)‖g_x‖₁. Under the standard additive uniform-noise approximation, Var[Δm] ≈ (s_b²/12)‖g_x‖² and E[Δm] ≈ (s_b²/24)tr(H_x). This is an approximation, because RTN is deterministic.
- (E3) LiRA's power for sample x is set by the separation of its IN and OUT logit-scaled confidence distributions, d(x) = (μ_in − μ_out)/σ (Carlini et al.).\[27\]
- (E4) Post-processing: a deterministic Q applied to θ cannot create DP; Q∘A is exactly as private as A. By the data-processing inequality, white-box advantage on Q(θ) ≤ white-box advantage on θ. This ordering does **not** hold for black-box outputs, and does not hold when Q uses calibration data, since AdaRound and GPTQ depend on D_cal, which is a new channel for D_cal members.
- (E5) Yeom et al.: threshold-attack advantage is tied to the generalization gap, and ε-DP bounds membership advantage by e^ε − 1.\[51\]
- (E6) Stochastic rounding alone is unbiased but not DP: outputs with zero probability give unbounded privacy loss. RQM obtains Rényi DP only by adding random subsampling of quantization levels before randomized rounding (Youn et al.).\[4\]

**Proposed half-page intuition (your contribution):**
- (C1, conjecture) Memorized and tail members sit at high margin with large ‖g_x‖ and tr(H_x) (supported indirectly by Liu et al. and Tran et al.). So quantization shrinks μ_in − μ_out most for them, which predicts "protection on average".
- (C2, conjecture) If the reference models are FP while the target is quantized, members' scores are biased toward the OUT distribution, which inflates apparent protection. Matching reference precision should restore much of the signal.
- (C3, conjecture) Because Var[Δm] ∝ s_b², the effect should be negligible until s_b reaches the scale of typical member margins. That predicts a threshold, consistent with the 4-bit-null / 2-bit-collapse pattern, with INT3 as the knee.

### B7. DP-SGD baseline and the privacy–utility–efficiency triangle
- **CIFAR-100 from scratch is hard under DP.** Tang et al. (NeurIPS 2023), using De et al.'s recipe with WRN-16-4, report 30.73% / 34.45% / 39.66% / 44.22% at ε = 3/4/6/8, versus 66.68% at ε=∞ (clipping only). De et al. reach 81.8% at ε=8 only with ImageNet-32 pretraining.\[7\]\[8\]
- **Purchase-100 / Texas-100.** At ε=4, DP-SGD gives 56.0% and 39.1% test accuracy, versus 83.2% and 52.3% undefended (SELENA, USENIX Security 2022; snippet-level verification).\[52\]\[53\]\[54\]
- **Text.** Li et al. (ICLR 2022) report RoBERTa-base SST-2 at 86.12% (ε=3) and 85.89% (ε=8) with full fine-tuning.\[55\] No peer-reviewed AG News DP number was found, so you will produce your own.
- **Efficiency.** Opacus overhead is 2–2.9× per epoch for CNNs and 25–30× for an LSTM (Yousefpour et al.).\[56\]
- **DP + quantization interact badly.** DPQuant reports up to a 40.8% accuracy drop when DP training is naively quantized (ResNet-50, GTSRB), recovered to under 2% by scheduling.\[57\]
- **Auditing.** Jagielski et al. (2020) and Steinke et al. (2023) show empirical leakage under DP is usually far below the analytic bound.\[7\]\[51\] Expect DP points at roughly the FPR floor.

### B8. NLP and LLM specifics
- Duan et al. (COLM 2024) find MIAs on pretrained LLMs barely beat chance. Apparent successes trace to distribution shift (temporal or n-gram overlap) between members and non-members.\[58\] Meeus et al. (SaTML 2025) reach a similar critique.
- So Haque et al.'s code-LLM finding (ROC-AUC on pretrained Pythia, CodeGen and GPT-Neo; dynamic quantization lowers risk by 8.8%, 4-bit static by 1.1%, 8-bit by 0.04%) is weak evidence: AUC-only, and a pretraining-membership setting.\[14\]\[59\]
- Fine-tuned classifiers with random member/non-member splits from the same distribution avoid this problem. AG News with DistilBERT is the right choice.
- Kapelinski & Kreutz show that at 4 bits the quantizer, not the bit-width, drives PII extraction. AWQ and GPTQ reproduced 0 planted records, versus 5.3% for GGUF Q4_K_M, which they attribute to calibration-induced rounding error in rare-token channels.\[16\]
- "Bits and Memories" finds quantization erases memorization faster than capability but concludes compression is not a privacy defence.\[17\]
- Sequence length and tokenization: normalise per-token loss, and use LiRA on the sequence-level logit-scaled confidence of the label (classification) rather than raw summed loss.

### B9. Tooling and datasets
- **Attack tooling:** ML Privacy Meter (LiRA/RMIA implementations), the LiRA reference code, Opacus, TensorFlow Privacy, ART.
- **INT3 needs simulated (fake) quantization.** Prior work does this: Zhang et al. simulate 2- and 1.58-bit with per-channel asymmetric weight quantization,\[12\] and Fu et al. use method-specific simulators.
- **Recommendation:** run fake-quant for all bit-widths in one code path (RTN per-channel plus AdaRound or GPTQ). Check INT8 parity against PyTorch native INT8 on a subset.
- **Calibration hygiene:** draw calibration samples from the training set (Zhang et al. use a fixed 1024) and record which ones.\[12\]
- **Split conventions:** CIFAR-100 uses the Carlini protocol, with each reference model trained on a random 50% so that every point is IN for half the models.\[36\] Purchase-100 and Texas-100 come from Shokri et al.

## Part C — Evidence Extraction Table

| Ref | Year | Venue (PR/pre) | Model/data | Compression, bits | When | Attacks | #Ref | Metrics | Direction, size | Tail? | DP? | Code | Rel |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Fu, Li, Wang | 2026 | arXiv 2610.37488 (pre) | ResNet-18, MobileNetV2, MLP; CIFAR-100, CINIC-10, Location, Texas | PTQ (PQ, AdaRound, QDrop), QAT (PACT, BSQ, HAWQ); W+A 2/4/6/8, mixed | PTQ+QAT | C-MIA, ML-Leaks, SAMIA, Ent, M-Ent, RMIA, WB-S, WB-P | n/r | Attack acc; TPR@1% (appendix) | Neutral at 8, small at 4, strong at 2 (with utility collapse) | Example-level RMIA; no subgroup | DP as add-on defence | github JefffffFu/Priv-QDNN | H |
| Zhang et al. | 2025 | arXiv 2512.15335; IEEE TrustCom 2025 (per Fu et al.) | ResNet-18; CIFAR-10/100, TinyImageNet | AdaRound, BRECQ, OBC; W-only 4/2/1.58 | PTQ | LiRA on/offline | 64 | TPR@0.1%, log-AUROC | ≈FP at 4; −99% at 1.58 | N | N | n/r | H |
| Aubinais et al. | 2025 | arXiv 2502.06567; TMLR (reported) | Theory + small models | Fixed/adaptive PTQ | PTQ | MIS (optimal attacker) | — | MIS | Depends on loss distribution | N | N | n/r | H |
| CompLeak (Li et al.) | 2025 | USENIX Security 2026 (per Fu et al.); arXiv 2507.16872 | VGG16, ResNet18, MobileNetV2 | Prune, INT8 quant, clustering (TF-Lite, PyTorch Mobile) | Post | NR/SR/MR meta-classifier | shadow | Acc (mainly) | INT8 ≈ FP; pairing leaks more | N | N | n/r | H |
| Kowalski et al. | 2022 | ICIP (PR) | CNNs | DoReFa | QAT | Shadow classifier | shadow | Acc, precision, F1 | Protects (weak) | N | N | n/r | M |
| Famili & Lao | 2023 | Sensors (PR) | ResNet; CIFAR-10 | MIA-aware quant | QAT | Shadow classifier | shadow | Acc, recall, F1 | Protects (−14% acc) (weak) | N | N | n/r | M |
| GECKO | 2020 | arXiv 2010.00912 | Embedded CNNs | Quant, prune | QAT/retrain | Shadow | shadow | Acc | Quant protects; prune+retrain leaks | N | Y | n/r | L |
| Haque et al. | 2025 | AIware (PR) | Pythia, CodeGen, GPT-Neo | Static/dynamic 4/8 | PTQ | 4 MI scores | — | ROC-AUC | Small protects | N | N | n/r | M |
| Kapelinski & Kreutz | 2026 | arXiv 2609.25014 | 0.5–7B SLMs, PII canaries | AWQ, GPTQ, GGUF; 2–8 | PTQ after FT | Extraction + MIA | — | Extraction rate | Quantizer-dependent | N | N | n/r | M |
| Bits and Memories | 2026 | arXiv 2607.25451 | LLMs | Two quantizers | PTQ | Verbatim extraction | — | Extraction | Memorization forgotten first | N | N | GitHub | M |
| Wang et al. | 2021 | IJCAI (PR) | LeNet, VGG | Pruning | Train | Shadow | shadow | Acc | Protects (−13.6%) | N | Y | n/r | M |
| Yuan & Zhang | 2022 | USENIX Sec (PR) | CNNs | Pruning + FT | Post+FT | SAMIA etc. | shadow | Acc, TPR | Leaks more | Partial | N | n/r | H |
| Jagielski et al. | 2023 | NeurIPS (PR) | Vision, text | Distillation | — | LiRA-style | many | TPR@low FPR | Limited protection | Per-example | N | n/r | H |
| Hooker et al. | 2019 | arXiv 1911.05248 | ResNet/WRN; ImageNet, CIFAR-10 | Prune, int8 | Post | — | — | Acc, PIEs | Tail harmed | Y | N | n/r | H |
| Hooker et al. | 2020 | arXiv 2010.03058 | CelebA | Prune, int8 | Post | — | — | Group error, CIEs | Bias amplified | Y | N | n/r | H |
| Liu et al. | 2025 | ICML (PR) | UTKFace, CIFAR | PTQ/QAT low-bit | Both | — | — | Group acc | QAT less fair | Y | N | n/r | H |
| Quant disparity | 2025 | arXiv 2509.07222 | UTKFace | PTQ to int2 | PTQ | — | — | Group acc | Minorities harmed | Y | N | n/r | M |
| Tran et al. | 2022 | arXiv 2205.13574 (NeurIPS reported) | Vision | Pruning | Post | — | — | Group acc | Disparity\[50\] | Y | N | n/r | M |
| Carlini et al. (LiRA) | 2022 | IEEE S&P (PR) | CIFAR, ImageNet, WikiText | — | — | LiRA | 256 | TPR@0.1% | — | Per-example | N | public | H |
| Zarifzadeh et al. (RMIA) | 2024 | ICML (PR) | CIFAR, Purchase | — | — | RMIA | 1–254 | TPR@low FPR | — | N | N | Privacy Meter | H |
| Hayes et al. | 2025 | arXiv 2505.18773 | LLMs | — | — | LiRA vs RMIA | up to many | TPR@1e-4 | — | N | N | n/r | M |
| Duan et al. | 2024 | COLM (PR) | Pythia | — | — | 5 LLM MIAs | — | AUC, TPR@1% | Near chance | N | N | MIMIR | M |
| DPQuant | 2025 | arXiv 2509.03472 | ResNet-18/50 | FP4/INT4 in DP training | Train | — | — | Acc | Up to −40.8% naive | N | Y | n/r | M |
| RQM (Youn et al.) | 2023 | arXiv 2306.11913 | FL | Randomized quant | Train | — | — | RDP | Formal DP | N | Y | n/r | M |
| Tang et al. (DP-RandP) | 2023 | NeurIPS (PR) | WRN-16-4 CIFAR-100 | — | — | — | — | Acc | 44.22% @ ε=8\[8\] | N | Y | n/r | M |
| De et al. | 2022 | arXiv 2204.13650 | WRN | — | — | — | — | Acc | 81.8% @ ε=8 (pretrained)\[7\] | N | Y | public | M |

## Part D — Gap Analysis and Novelty Check

**Coverage matrix** (✓ = found, with source; ✗ = not found):

| | Strong attack (LiRA/RMIA) | TPR@≤1% FPR | Sub-4-bit | Subgroup/tail MIA | NLP setting | Rounding→margin theory | Side-by-side DP |
|---|---|---|---|---|---|---|---|
| Pruning | ✓ partial (Yuan & Zhang) | ✓ partial | n/a | ✗ (accuracy only: Hooker, Tran) | ✗ | ✗ | ✓ weak (Wang) |
| Distillation | ✓ (Jagielski) | ✓ | n/a | ✓ per-example only | ✓ (Jagielski) | ✗ | ✗ |
| Quant PTQ | ✓ (Zhang; Fu, RMIA) | ✓ (Zhang 0.1%; Fu 1%) | ✓ 2/1.58 (Zhang), 2 (Fu); **INT3 ✗** | ✗ | AUC-only (Haque); extraction (Kapelinski) | Partial (Aubinais: loss distribution, not margin) | ✗ |
| Quant QAT | ✓ (Fu) | ✓ 1% (appendix) | ✓ 2-bit (Fu) | ✗ | ✗ | ✗ | Add-on only (Fu) |
| DP-SGD | ✓ (auditing literature) | ✓ | n/a | Accuracy disparity (Bagdasaryan) | ✓ (Li et al.) | n/a | — |

**Closest prior works and how you differ (confidence in brackets):**
1. Fu et al. 2026. You use weight-only PTQ at INT3, many-model LiRA at TPR@0.1%, subgroup and tail disparity, and DP-SGD at matched utility rather than as an add-on [high].
2. Zhang et al. 2025. You add INT8/INT3, tabular and NLP data, subgroup analysis, matched-precision references, and a DP baseline [high].
3. Aubinais et al. 2025. You give a per-sample margin/curvature mechanism and test it empirically, rather than an asymptotic procedure-level indicator [medium].
4. CompLeak 2025. You run the FP-vs-quantized differencing attack as a likelihood-ratio test at low FPR, rather than a meta-classifier scored by accuracy [high].
5. Liu et al. 2025. You measure disparity in *membership vulnerability*, not accuracy [high].

**Contribution statements, ranked by novelty × feasibility:**
1. *Tail-aware privacy audit of 3–8-bit weight PTQ.* First per-sample and per-subgroup LiRA/RMIA analysis showing how quantization redistributes vulnerability across memorization quantiles and classes, including the untested INT3 knee. Novelty high, feasibility high.
2. *Iso-utility comparison with DP-SGD and an accuracy-matched control.* Separates "privacy from quantization" from "privacy from lost accuracy". Novelty high, feasibility medium (DP runs are the costliest).
3. *Threat-model corrections:* matched vs mismatched reference precision, plus an FP-vs-INT3 differencing LiRA. Novelty medium-high, feasibility high: it reuses the reference pool.

**Most likely direction.** Expect no measurable change at INT8, consistent with Fu et al. and CompLeak.\[11\]\[29\] At INT4 with RTN, expect a small drop on ResNet-18/CIFAR-100 and possibly larger on fragile architectures. At INT3 with RTN, expect a clear drop in average TPR@0.1% alongside an accuracy loss. With AdaRound or GPTQ at INT3, expect a smaller drop, because better rounding preserves the margins that carry membership signal. Expect leakage to become *more concentrated* in high-memorization members (higher Gini of per-sample vulnerability) even as the mean falls.

**Surprising findings worth headlining:**
- (a) At equal accuracy, INT3 gives no more privacy than an early-stopped FP model or DP-SGD.
- (b) Matched quantized references restore most of the leakage, so earlier "protection" partly reflected a mismatched attack.
- (c) Differencing FP and INT3 beats attacking either model alone.
- (d) Calibration samples leak more than other members.

**Cheapest additions against an "incremental" verdict:** (b) and (c) cost almost nothing, since they only need quantizing the reference pool and scoring a pair. The accuracy-matched control costs one extra set of early-stopped checkpoints from the same runs.

## Part E — Methods Recommendations

**Key design choice: quantize the reference models too.** None of the strong-attack papers clearly reports matched-precision references. Zhang et al. train 64 FP-recipe shadow models; whether they quantized them is not stated in the sections reviewed.\[12\] PTQ is post hoc, so you can quantize every reference model at every bit-width cheaply. Report both conditions.

**Compute plan (T4 GPU-hours; estimates assume AMP and GPU-side augmentation; verify with a 3-model pilot on day 1):**

| Block | Count | h/model | GPU-h |
|---|---|---|---|
| CIFAR-100 ResNet-18 FP pool (50% splits, 100 epochs) | 128 | 0.6 | 77 |
| CIFAR-100 MobileNetV2 pool (architecture check) | 64 | 0.5 | 32 |
| PTQ: RTN all models × INT8/4/3; AdaRound/GPTQ INT4/3 on 64 | — | — | 20 |
| QAT INT4/INT3 fine-tune (10–15 epochs from FP) | 64×2 | 0.12 | 15 |
| DP-SGD CIFAR-100 (GroupNorm ResNet-18, Opacus) ε∈{1,8} | 17×2 | 2.5 | 85 |
| Purchase-100 and Texas-100 MLPs: FP 256 each; DP ε∈{1,4,8} × 64 | ~900 | <0.01 | 10 |
| AG News DistilBERT FP pool + INT8/4/3 | 64 | 0.15 | 10 |
| AG News DP fine-tune ε=8 | 17 | 0.4 | 7 |
| Scoring (all models × 5 precisions × 2 augmentations) | — | — | 15 |
| **Total** | | | **≈271** |
| **With 30% rerun margin** | | | **≈352 (well under ~900)** |

- **Parallelism:** run one pool per T4, two jobs at a time. The pools finish in about 4–5 days of wall-clock.
- **Fallback:** 16 references with offline RMIA, which per Zarifzadeh et al. matches or beats offline LiRA at low reference counts.\[23\]\[34\] Expect TPR@0.1% to be underestimated; LiRA degrades quickly below 64 models (Carlini et al.).\[28\]
- **DP points:** 16 OUT references with offline RMIA is enough, because DP targets sit near the floor.

**Controlling confounds:**
- *Accuracy matching.* Save FP checkpoints at epochs giving the same test accuracy as each quantized model, and plot TPR against accuracy (a privacy–utility frontier).
- *Same splits.* Use identical member/non-member splits and the same target models across all precisions.
- *Multiple targets.* Rotate 8 targets out of the pool (leave-one-out).
- *Confidence intervals.* Bootstrap 95% CIs on TPR@0.1%.
- *Sample size.* At 0.1% FPR you need at least 10,000 non-members to get about 10 false positives. The CIFAR-100 protocol (about 30k per side), Purchase-100 and AG News all exceed this.
- *Subgroups.* Per-class TPR@0.1% is not estimable (about 300 points per class). Calibrate one global threshold at 0.1% FPR and report each group's TPR at that threshold, plus per-group TPR@1%.

**Subgroups and disparity metrics:**
- Groups: memorization deciles (from the pool), loss-rank deciles, CIFAR-100 classes and superclasses, Purchase/Texas class-frequency tiers. Purchase features are anonymized, so frame these as frequency/minority proxies, not demographics.
- Metrics: max−min group TPR, the ratio of top- to bottom-decile TPR, Gini of per-sample LiRA scores, and the fraction of members above a vulnerability threshold.

**DP-SGD settings:**
- Clipping C=1. CIFAR-100: GroupNorm, batch about 1024 via virtual batching, 30–50 epochs, ε∈{1,8}, δ=1e-5. Expect roughly 30–44% accuracy from scratch.\[7\]\[8\]
- MLPs: ε∈{1,4,8}.
- AG News: DP fine-tuning at ε=8.

**Minimal grid for 6 pages:**
- 3 datasets × {FP16, INT8, INT4, INT3} × {RTN, AdaRound/GPTQ}, weight-only.
- QAT INT4/INT3 on CIFAR-100 only.
- DP points.
- Attacks: online/offline LiRA (128/64 refs), RMIA (4 refs), LOSS, last-layer gradient norm. Label-only goes in the appendix if time allows.
- Matched vs mismatched references; FP–INT3 differencing.

## Part F — Paper Blueprint (6 pages)

**Outline:**
- Abstract and Introduction (0.9 page): edge/photonic low-precision motivation and contributions.
- Related Work (0.7).
- Threat Model and Theory (0.8).
- Experimental Setup (0.9).
- Results (1.8): aggregate; tail/subgroup; DP and iso-utility; differencing and matched references.
- Discussion and Limitations (0.4).
- References (0.5).

**Figures and tables:**
- F1: log-scale ROC per precision (CIFAR-100).
- F2: TPR@1%/0.1% vs bit-width, with DP points and the accuracy-matched FP curve overlaid.
- F3: TPR by memorization decile per precision (the disparity headline).
- F4: histogram of margin shift Δm for members vs non-members, split by tail vs head.
- T1: accuracy and TPR summary across datasets.
- T2: matched vs mismatched references, and the differencing attack.

**Draft Related Work** (original wording; bracketed keys map to your BibTeX):

Membership inference asks whether a specific record was part of a model's training set. It began with shadow-model classifiers [shokri2017] and was linked to overfitting through the notion of membership advantage [yeom2018].\[51\] Later work showed that average-case metrics overstate how well early attacks work. Carlini et al. [carlini2022lira] argued that an attack matters only if it identifies members confidently, and introduced the likelihood-ratio attack (LiRA), which fits per-example score distributions from many reference models and is evaluated by true-positive rate at very low false-positive rates.\[30\] RMIA [zarifzadeh2024] keeps most of this power with only a handful of reference models, and calibration-based and quantile-regression attacks [watson2022; bertran2023] further reduce cost.\[27\] For language models, attacks on pretraining data are close to chance once distribution shift between members and non-members is removed [duan2024], so fine-tuned models are the more informative test.

Vulnerability is spread unevenly. Theory and experiments on long-tailed data show that rare and atypical examples must be memorized to be learned [feldman2020; feldman2020zhang]. These examples are the easiest to attack, and removing them exposes others [carlini2022onion]. Compression affects the same region of the data. Pruned and quantized networks keep their top-line accuracy but lose disproportionately on hard, under-represented examples [hooker2019; hooker2020].\[2\]\[60\] Recent analyses trace quantization-induced unfairness to larger gradient norms and curvature for minority groups, and find quantization-aware training worse than post-training quantization in this respect [liu2025unfair].

The privacy consequences of compression are less settled. Early studies proposed pruning [wang2021prune] and quantization [kowalski2022; famili2023] as defences, but measured success with shadow-classifier accuracy, which does not reflect worst-case risk. Under stronger evaluation, pruning followed by fine-tuning can increase leakage [yuan2022], and distilled students reproduce much of their teachers' membership signal [jagielski2023]. For quantization specifically, a LiRA-based study of post-training quantization found 4-bit models about as vulnerable as full-precision ones, with large reductions only at 2 bits or below [zhang2025bits]. A broader benchmark of eight attacks and six quantizers reached the same conclusion for 4–8 bits and noted strong architecture dependence [fu2026revisiting]. Theoretical work characterizes the membership security of quantization procedures through the distribution of per-sample losses [aubinais2025], and attacks that combine an original model with its compressed versions extract more than either alone [li2025compleak]. Studies of quantized language models report reduced pretraining-membership AUC [haque2025] and show that the choice of 4-bit quantizer changes how much personal data a fine-tuned model can reproduce [kapelinski2026].

Differential privacy is the only formal guarantee in this space. DP-SGD [abadi2016] bounds membership advantage but costs considerable accuracy, especially for under-represented groups [bagdasaryan2019], and auditing shows that real leakage is usually far below the analytic bound [jagielski2020audit; steinke2023].\[7\]\[51\] Deterministic rounding is a post-processing step and cannot add a formal guarantee. Randomized quantization can, but only with extra randomness [youn2023rqm], and naively quantizing DP training loses accuracy disproportionately [gao2025dpquant]. No prior work evaluates sub-4-bit weight quantization against strong attacks at the level of individual samples and subgroups, or against DP-SGD at equal utility. This paper does both.

**Likely reviewer objections and answers:**
- *"Deterministic quantization cannot give formal privacy."* Agreed, and stated as (E4). The paper measures empirical attack signal, compares it with DP at equal utility, and makes no guarantee claims.
- *"Prior work is AUC-only, so why trust your numbers?"* You report TPR@0.1% with 64–128 references, CIs and multiple targets, following Carlini et al.
- *"Protection is just accuracy loss."* The accuracy-matched FP control and the iso-utility DP comparison address this directly.
- *"Fake quantization is not real deployment."* INT8 parity is checked against native kernels; INT3 has no standard kernel, and prior work simulates it as well.
- *"Incremental over Fu et al. and Zhang et al."* You add INT3, subgroup and tail disparity, matched references, differencing, NLP, and DP comparison.
- *"Venue fit."* Edge deployment, plus photonic accelerators limited to about 2–4 effective bits.

**QPAIN framing hooks (cite, don't force):**
1. Edge/IoT. Fu et al. and CompLeak explicitly motivate quantized deployment on IoT and mobile frameworks (TF-Lite, PyTorch Mobile).\[11\]\[29\]
2. Analog photonic inference. A 2026 Neural Computing and Applications paper (AQ-PANN) notes that noise limits photonic hardware to typically 2–4 bits. A 2026 Nature Communications photonic tensor processor paper targets about four-bit tolerance.\[61\]\[62\]

Use Track 02 as primary and Track 03 (edge/IoT) as the alternative.

**Similarity compliance:** the review text and Related Work draft above are original wording. Do not paste abstracts. Keep any quoted phrase under one line, and cite each finding once rather than restating it per section.

## Caveats

- Fu et al. 2026 is a **preprint**. Zhang et al. 2025 is cited by Fu et al. as IEEE TrustCom 2025; confirm that venue version before submission. Re-run an arXiv search for October–December 2026 a few days before the deadline.
- Several numbers are reported here as the papers report them, and some (SELENA DP accuracies, Aubinais TMLR status, Tran NeurIPS venue, Opacus venue) were verified only at snippet level. GECKO's authors and venue are UNVERIFIED and should stay out of the main list until checked.
- PRISMA counts are approximate and drawn from web-search records, not database exports. Regenerate them from IEEE Xplore, ACM DL, Scopus and arXiv exports for the paper.
- The compute estimates are planning figures. The 0.6 h per ResNet-18 model assumes efficient data loading on a T4; confirm with a pilot.
- Per this deliverable's format, the formal IEEE reference list and BibTeX are produced in a separate citation pass. The venue, year and arXiv/DOI identifiers in the evidence table are the verified anchors for building them.

## Must-Cite List, First Reads, and Open Questions

**Top-15 must-cite (ranked):**
1. Fu et al. 2026 (arXiv 2610.37488)
2. Zhang et al. 2025 (arXiv 2512.15335)
3. Carlini et al., IEEE S&P 2022 (LiRA)
4. Zarifzadeh et al., ICML 2024 (RMIA)
5. Aubinais et al. 2025
6. CompLeak 2025
7. Hooker et al. 2019
8. Liu et al., ICML 2025
9. Kowalski et al., ICIP 2022
10. Famili & Lao, Sensors 2023
11. Yeom et al., CSF 2018
12. Abadi et al., CCS 2016
13. Feldman & Zhang, NeurIPS 2020
14. Jagielski et al., NeurIPS 2023
15. Shokri et al., IEEE S&P 2017

**Read in full first:** Fu et al. 2026; Zhang et al. 2025; Carlini et al. 2022; Aubinais et al. 2025; Liu et al. 2025.

**Open questions your experiments can answer:**
1. Is INT3 the privacy knee for weight-only PTQ?
2. Does quantization reduce or concentrate leakage among high-memorization and minority members?
3. How much measured "protection" disappears with matched-precision references?
4. Does an FP–INT3 differencing likelihood-ratio attack exceed attacks on either model alone?
5. At equal accuracy, does quantization match, beat, or lose to DP-SGD and early stopping?
6. Do PTQ calibration samples become more exposed?
7. Do fine-tuned NLP classifiers follow the vision pattern?

## Sources

1. [CHARACTERISING BIAS IN COMPRESSED MODELS Sara Hooker ∗ Google Research](https://arxiv.org/pdf/2010.03058)
2. [\[PDF\] What Do Compressed Deep Neural Networks Forget](https://www.semanticscholar.org/paper/What-Do-Compressed-Deep-Neural-Networks-Forget-Hooker-Courville/37d87f24841987ae64e871088efb6c1df6d405d4)
3. [\[2303.03446\] Students Parrot Their Teachers: Membership Inference on Model Distillation](https://arxiv.org/abs/2303.03446)
4. [Randomized Quantization is All You Need for Differential Privacy in Federated](https://arxiv.org/pdf/2306.11913)
5. [Against Membership Inference Attack: Pruning Is All You Need](https://mlanthology.org/ijcai/2021/wang2021ijcai-against/)
6. [NeurIPS Poster Students Parrot Their Teachers: Membership Inference on Model Distillation](https://neurips.cc/virtual/2023/poster/71209)
7. <https://arxiv.org/html/2204.13650v2>
8. <https://proceedings.neurips.cc/paper_files/paper/2023/file/7058bc192a37f5e5a57398887b05f6f6-Paper-Conference.pdf>
9. [dblp: Azadeh Famili](https://dblp.org/pid/261/4003.html)
10. [Philippe Formont](https://mila.quebec/en/directory/philippe-formont)
11. [Revisiting Privacy Risks in Quantized Deep Neural Networks](https://arxiv.org/html/2610.37488)
12. <https://arxiv.org/html/2512.15335v1>
13. [Bits and Memories: Measuring Verbatim ExtractionAcross LLM Quantization](https://arxiv.org/html/2607.25451v1)
14. [(PDF) How Quantization Impacts Privacy Risk on LLMs for Code?](https://www.researchgate.net/publication/394262935_How_Quantization_Impacts_Privacy_Risk_on_LLMs_for_Code)
15. [Md Nazmul Haque - Homepage](https://nazmul-me.github.io/)
16. <https://arxiv.org/pdf/2609.25014>
17. [Bits and Memories: Measuring Verbatim Extraction Across LLM Quantization](https://arxiv.org/pdf/2607.25451)
18. [Understanding the Unfairness in Network Quantization](https://proceedings.mlr.press/v267/liu25au.html)
19. [\[2509.07222\] Explaining How Quantization Disparately Skews a Model](https://arxiv.org/abs/2509.07222)
20. [arxiv.org](https://arxiv.org/abs/2509.03472v1)
21. [Randomized Quantization is All You Need for Differential Privacy in Federated Learning](https://arxiv.org/html/2306.11913)
22. [RQP-SGD: Differential Private Machine Learning through Noisy SGD and Randomized Quantization](https://arxiv.org/html/2402.06606v1)
23. [Exploring the limits of strong membership inference attacks on large language models](https://arxiv.org/html/2505.18773)
24. [Revisiting the LiRA Membership Inference Attack Under Realistic Assumptions](https://arxiv.org/html/2603.07567v1)
25. [Towards Privacy Aware Deep Learning for Embedded Systems](https://arxiv.org/html/2010.00912.pdf)
26. [QMGeo: Differentially Private Federated Learning via Stochastic Quantization with Mixed Truncated Geometric Distribution](https://arxiv.org/html/2312.05761)
27. [A Critical Review on the Effectiveness and Privacy Threats of Membership Inference Attacks](https://arxiv.org/pdf/2603.22987)
28. [Membership Inference Attacks From First Principles](https://www.computer.org/csdl/proceedings-article/sp/2022/131600b519/1FlQBPf7ixy)
29. <https://arxiv.org/abs/2507.16872>
30. [Membership Inference Attacks From First Principles](https://www.alphaxiv.org/abs/2112.03570)
31. [Low-Cost High-Power Membership Inference Attacks](https://arxiv.org/pdf/2312.03262)
32. [Low-Cost High-Power Membership Inference Attacks](https://www.alphaxiv.org/abs/2312.03262)
33. [Low-Cost High-Power Membership Inference Attacks \[Quick Review\]](https://liner.com/review/lowcost-highpower-membership-inference-attacks)
34. [Low-Cost High-Power Membership Inference Attacks - GitHub](https://raw.githubusercontent.com/mlresearch/v235/main/assets/zarifzadeh24a/zarifzadeh24a.pdf)
35. [Exploring the limits of strong membership inference attacks ...](https://afedercooper.info/paper/hayes2025strongmia.pdf)
36. [Revisiting the LiRA Membership Inference Attack Under Realistic Assumptions](https://crysp.petsymposium.org/popets/2026/popets-2026-0105.pdf)
37. [Membership Inference Attacks by Exploiting Loss Trajectory](https://yangzhangalmo.github.io/papers/CCS22-LossTrajectory.pdf)
38. [Deep Neural Network Quantization Framework for Effective Defense against Membership Inference Attacks - PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10538103/)
39. [Deep Neural Network Quantization Framework for Effective Defense against Membership Inference Attacks](https://par.nsf.gov/biblio/10496635-deep-neural-network-quantization-framework-effective-defense-against-membership-inference-attacks)
40. [\[2502.06567\] Membership Inference Risks in Quantized Models: A Theoretical and Empirical Study](https://ar5iv.labs.arxiv.org/html/2502.06567)
41. [Membership Inference Risks in Quantized Models: A Theoretical and Empirical Study — Lacuna](https://lacuna.tiptreesystems.com/work/membership-inference-risks-in-quantized-models-a-theoretical-and-empirical-study/wrk_4e0fc10efcf584105c5a2dcc24c8305a)
42. [Against Membership Inference Attack: Pruning is All You Need](https://arxiv.org/pdf/2008.13578)
43. [Revisiting Privacy Risks in Quantized Deep Neural Networks](https://arxiv.org/pdf/2610.37488)
44. [What Do Compressed Deep Neural Networks Forget? Sara Hooker ∗ Google Brain](https://arxiv.org/pdf/1911.05248v2)
45. [What Do Compressed Deep Neural Networks Forget?](https://arxiv.org/html/1911.05248v3)
46. [Bias in Compressed Models](https://www.emergentmind.com/papers/2010.03058)
47. [ICML Poster Understanding the Unfairness in Network Quantization](https://icml.cc/virtual/2025/poster/43689)
48. [Understanding the Unfairness in Network Quantization](https://mlanthology.org/icml/2025/liu2025icml-understanding/)
49. [Explaining How Quantization Disparately Skews a Model — Lacuna](https://lacuna.tiptreesystems.com/work/explaining-how-quantization-disparately-skews-a-model/wrk_d4f133579ae60b73dd473b74e6c91631)
50. [Pruning has a disparate impact on model accuracy](https://arxiv.org/abs/2205.13574)
51. <https://arxiv.org/pdf/1902.08874>
52. [Overconfidence is a Dangerous Thing: Mitigating Membership Inference Attacks by Enforcing Less Confident Prediction](https://arxiv.org/html/2307.01610)
53. [Mitigating Membership Inference Attacks by Self-Distillation Through a Novel](https://arxiv.org/pdf/2110.08324)
54. [Mitigating Membership Inference Attacks by Self-DistillationThrough a Novel Ensemble Architecture](https://arxiv.org/html/2110.08324v1)
55. <https://arxiv.org/pdf/2110.05679>
56. <https://arxiv.org/pdf/2109.12298v4>
57. [DPQuant: Efficient and Private Model Training via Dynamic Quantization Scheduling \[Quick Review\]](https://liner.com/review/dpquant-efficient-and-private-model-training-via-dynamic-quantization-scheduling)
58. [Do Membership Inference Attacks Work on Large Language Models? (arXiv:2402.07841v2) — HypePaper](https://hypepaper.app/papers/0f7f9325-1192-47c9-8a33-7ee491f41f4d)
59. [How Quantization Impacts Privacy Risk on LLMs for Code?](https://arxiv.org/html/2508.00128)
60. [\[1911.05248\] What Do Compressed Deep Neural Networks Forget?](https://arxiv.org/abs/1911.05248)
61. [Noise-resilient photonic neural networks through adaptive quantization](https://link.springer.com/article/10.1007/s00521-026-11984-6)
62. [Deep neural network inference on an integrated, reconfigurable photonic tensor processor](https://www.nature.com/articles/s41467-026-71599-2)

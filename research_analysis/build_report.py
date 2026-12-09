from pathlib import Path
import csv,json,re
B=Path(__file__).resolve().parent;R=B.parent; T=B/'tables'
papers=json.load(open(B/'corpus_manifest.json')); P={p['paper_key']:p for p in papers}
def save(name,rows):
 with open(T/name,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def md(rows,cols):
 def esc(v):return str(v).replace('|','/').replace('\n',' ')
 return '| '+' | '.join(c[1] for c in cols)+' |\n| '+' | '.join('---' for c in cols)+' |\n'+'\n'.join('| '+' | '.join(esc(row.get(c[0],'')) for c in cols)+' |' for row in rows)
gaps=[
 dict(gap_id='G1',question='Does weight-only PTQ redistribute training-membership exposure across prespecified groups at comparable held-out utility?',already_known='Quantization accuracy disparity; subgroup MIA; sample vulnerability under compression.',supporting_papers='P016;P019;P032;P093;P101;P121;P127;P153',evidence_scope='P032 subgroup/null-model analysis; P093 §§IV–VI; P121 main experiments; P127 §4.5; P153 §§III–VI',remaining_gap='A controlled interaction estimate separating utility, attack adaptation and subgroup false-positive rates, with paired member-risk transitions.',novelty_status='Promising synthesis gap in inspected sections; NOT first subgroup privacy or first compression sample analysis.',confounders='Group sample size; class difficulty; training imbalance; membership prior; attack variance.',validation='Paired checkpoints and held-out group metrics; fixed group definitions; permutation/null controls; group-specific FPR reporting.'),
 dict(gap_id='G2',question='How much apparent protection is caused by reference-model precision mismatch?',already_known='Famili & Lao use full-bitwidth shadows for quantized targets; CompLeak uses compression-aware shadows.',supporting_papers='P063;P049;P086;P124;P127;P144;P154',evidence_scope='P063 §4.2 p9; P127 pp5,8; P124 §4.2; P144 evaluation; P154 attack assumptions',remaining_gap='Quantify the target-precision × reference-precision interaction using the same checkpoints and attack budget, across PTQ algorithms.',novelty_status='Diagnostic benchmark contribution; adapting shadows is established, not a new attack principle.',confounders='Reference training distribution; training membership; calibration data; number of IN/OUT references; numerical kernels.',validation='FP/INT8/INT4/INT3 reference grid; freeze attack hyperparameters on development data; compare matched and mismatched results with CIs.'),
 dict(gap_id='G3',question='Does PTQ offer an empirical privacy advantage over nonprivate regularization or DP training at comparable held-out and group utility?',already_known='Privacy–utility plots and DP comparisons exist; DPQuant combines quantization with private training.',supporting_papers='P004;P012;P062;P093;P127;P132;P153',evidence_scope='P093 §IV; P127 defense evaluation; P153 §V/Fig6 (training-accuracy utility); P132 training objective',remaining_gap='A held-out utility-matched, subgroup-aware Pareto comparison with adaptive low-FPR attacks and explicit provenance of calibration data.',novelty_status='Potential evaluation contribution; do not claim first DP-versus-quantization comparison.',confounders='DP architecture changes; pretraining; optimization budget; calibration privacy; group utility differs despite matching average accuracy.',validation='Validation-selected early-stopping/weight-decay/DP grids; no target-test tuning; compare only overlapping utility intervals; report epsilon/delta separately.'),
 dict(gap_id='G4',question='Can training membership and calibration membership be experimentally separated for learned PTQ?',already_known='P093 calibrates on 1024 training records; P144 studies calibration composition; P114 studies calibration overfitting; P035 audits auxiliary validation-set membership and P036 audits reference-data membership. External ICLR2027 lead targets calibration membership.',supporting_papers='P026;P030;P035;P036;P093;P114;P144;external lead E1',evidence_scope='P093 §IV-A p4; P035 §5.3 pp9–10; P036 p7; P114 §5.3 p6; P144 §§4–5; E1 primary inaccessible',remaining_gap='Factorial inclusion interventions holding the training checkpoint fixed while calibration membership varies; especially interaction between training/calibration overlap and release access.',novelty_status='Unresolved; do not present calibration membership itself as novel. Obtain E1 primary text before promoting this direction.',confounders='Training/calibration overlap; exact-base access; fitted scales versus weights; query-only versus white-box; stochastic calibration.',validation='Four membership states; independent calibration draws; RTN data-independent control; learned PTQ; per-state metrics and audited export artifacts.'),
 dict(gap_id='G5',question='Is INT3 the first untested privacy regime?',already_known='P124 explicitly includes GPTQ-3/HQQ-3 and 3-bit molecular classifiers; BRECQ and LSQ already benchmark 3-bit quantization.',supporting_papers='P023;P030;P080;P124',evidence_scope='P124 pp6–8/Figs3–5; P030 Table2 p7',remaining_gap='Only task- and protocol-specific replication/interactions remain; no universal knee is established.',novelty_status='Broad novelty claim REFUTED.',confounders='Weights versus activations; algorithm; task; head precision; model architecture.',validation='Include INT3 as one prespecified condition; test nonmonotonic effects without assuming a knee.'),
 dict(gap_id='G6',question='Is paired FP/compressed low-FPR inference or an NLP extension new?',already_known='CompLeak has paired/multiple releases, TPR@0.1% FPR, BERT/GPT-2 and matched compression shadows; FD-MIA pairs biased/fair models with LiRA.',supporting_papers='P092;P124;P127;P144',evidence_scope='P127 Table3 pp7–10; P092 methods/experiments pp5–7',remaining_gap='Precisely defined access- and algorithm-specific extensions only; must beat existing joint attacks at equal budget.',novelty_status='Broad novelty claims REFUTED.',confounders='QAT/fine-tuning versus deterministic PTQ; access to original weights; query budget; hidden calibration data.',validation='Reproduce CompLeak and FD-MIA-style joint features before proposing a residual or joint-likelihood extension.')]
save('research_gaps.csv',gaps)
contributions=[
 dict(id='C1',proposal='Controlled audit of group and individual risk redistribution under weight-only PTQ',misses='We did not locate the exact G1 controlled interaction in the inspected sections; separate accuracy disparity, subgroup MIA and compression vulnerability are established prior art.',implementation='Paired checkpoint study; predefined class/difficulty groups; group-aware ROC and risk-transition tables; null-model calibration.',potential_novelty='Conditional: quantified interaction with utility and attack-adaptation controls, not the existence of disparity.',improvement='Prevents a favorable average leakage number from concealing changed exposure or elevated group false positives.',validation='CIFAR-10/100; RTN plus learned PTQ; FP/8/4/3/2; adaptive LiRA/RMIA; multiple target seeds and group uncertainty.',feasibility='Best primary direction; scalable after pilot; demographic claims require an additional appropriate dataset.',risk='Subgroup tails may be too sparse; effect may disappear under controls.',priority='1'),
 dict(id='C2',proposal='Precision-adaptation diagnostic for reproducible quantization privacy audits',misses='We did not locate the proposed fixed-matrix mismatch interaction in the inspected sections; matched compressed shadows and mismatch observations already exist.',implementation='Quantize a reusable reference pool with target-matched rules; cross precision grid; matched numerical/export settings; fixed attack budget.',potential_novelty='Conditional protocol/tool contribution; matched shadows themselves are prior art.',improvement='Separates quantization effects from attacker distribution mismatch.',validation='FP/INT8/INT4/INT3 reference-versus-target cells; reference-budget sensitivity; compare with CompLeak-informed matched baseline.',feasibility='Reusable reference training; learned reference quantization may dominate cost.',risk='Incremental as a standalone paper; best as C1 validity infrastructure.',priority='2'),
 dict(id='C3',proposal='Held-out utility and subgroup-aware privacy–efficiency Pareto benchmark',misses='DP comparisons exist, but training utility or aggregate accuracy alone can distort the practical comparison.',implementation='Validation-selected PTQ, early stopping, regularization, DP-SGD and DP+PTQ; matched architecture/pretraining where possible; measured storage and runtime.',potential_novelty='Conditional joint evaluation contribution; neither DP+quantization nor utility–privacy plots are new.',improvement='Tests whether apparent privacy gains survive utility controls and subgroup constraints.',validation='Compare overlapping held-out utility bands; quantify frontier uncertainty; test unseen attacks; preserve DP provenance and accounting.',feasibility='Moderate extension after C1/C2; DP sweeps can be the dominant training cost.',risk='No utility overlap or optimization imbalance; must report noncomparability rather than interpolate an advantage.',priority='3'),
 dict(id='C4',proposal='Factorial training-versus-calibration membership audit',misses='Overlapping calibration and training roles can confound membership interpretation; broad calibration leakage already has an external prior-art lead.',implementation='Independent training and calibration inclusion indicators, repeated calibration sets, single/paired release access; inspect scales and exported state.',potential_novelty='Unresolved until primary E1 is read; possible narrow interaction study, not discovery of calibration leakage.',improvement='Attributes leakage to the data-dependent stage that produced it.',validation='Four membership states, disjoint IID pools, data-independent RTN negative control, AdaRound/BRECQ, low-FPR uncertainty.',feasibility='Cheap retraining avoidance when checkpoint fixed; calibration repetitions still cost time.',risk='Highest novelty risk; do not make central claim until external overlap is resolved.',priority='4')]
save('proposed_contributions.csv',contributions)
bench=[
 dict(category='Dataset',choice='CIFAR-100',role='Primary privacy stress test',support='P093;P153;P049;P086',justification='Direct overlap between weight-only PTQ and broader quantized-network privacy studies; exposes class-level heterogeneity.',settings='ResNet-18 first; fixed data splits; report 100-class and predefined pooled-class results separately.',caveat='Small per-class nonmember counts do not support 0.1% FPR class estimates.'),
 dict(category='Dataset',choice='CIFAR-10',role='Primary replication/control',support='P093;P049;P086;P121',justification='Shared by PTQ privacy, strong MIA and quantization-fairness experiments.',settings='Same ResNet-18 protocol; controlled class imbalance as a separate intervention.',caveat='Class imbalance is not demographic minority status.'),
 dict(category='Dataset',choice='CINIC-10',role='Optional architecture/dataset cross-check',support='P153',justification='MobileNetV2 setting in PrivQNN differs from ResNet-18/CIFAR-100; enables factorial disentangling.',settings='Run both architectures on both datasets if making an architecture claim.',caveat='P153 architecture and dataset effects are confounded when only its two original pairs are compared.'),
 dict(category='Dataset',choice='TinyImageNet / Mini-ImageNet',role='Optional scale / CompLeak reproduction respectively',support='P093;P127',justification='TinyImageNet supports Bits for Privacy replication; Mini-ImageNet supports CompLeak replication.',settings='Keep these datasets distinct; document exact class subsets and preprocessing.',caveat='They are not interchangeable ImageNet-derived benchmarks.'),
 dict(category='Dataset',choice='Adult',role='Optional group-focused tabular extension',support='P032;P092',justification='Explicit subgroup privacy and fairness prior art supports its use for group estimation controls.',settings='MLP; predefined recorded groups; deduplicate/split by record before transforms; report group sample sizes.',caveat='Dataset labels have representational limitations; low-FPR group statistics may be underpowered.'),
 dict(category='Dataset',choice='UTKFace / FER2013',role='Optional replication of quantization accuracy disparity',support='P121',justification='Directly connects quantization fairness to the new privacy outcome.',settings='Use only if accessible under appropriate terms; fixed annotated groups, class/imbalance controls.',caveat='Biometric data and small groups complicate interpretation; not required for minimum study.'),
 dict(category='Dataset',choice='Purchase-100 / Texas-100',role='Optional tabular MIA comparability',support='P006;P047;P086;P153',justification='Established MIA task family; Texas is directly in PrivQNN. Exact usage per paper is in extraction CSV.',settings='Use exact released processed variant and MLP; record source, hash, label construction, preprocessing.',caveat='Availability/preprocessing can differ; do not invent demographic groups; Location is too small for headline rare-FPR claims.'),
 dict(category='Dataset',choice='SST-5 with BERT/GPT-2',role='Optional cross-modal CompLeak reproduction',support='P127',justification='Direct prior art already includes fine-tuned NLP; useful external validity, not novelty by itself.',settings='Known fine-tuning membership; fixed pretrained base; train only on designated target subsets.',caveat='Budget-dependent; pretraining membership is a separate question.'),
 dict(category='Model',choice='ResNet-18; MobileNetV2 second',role='Primary and replication architectures',support='P093;P153',justification='Direct overlap with closest prior art and manageable reference-model training.',settings='Identical architecture and recipe across paired FP/PTQ; same data/seed; explicit DP-compatible variant if needed.',caveat='Do not compare batchnorm FP against groupnorm DP without isolating the architecture change.'),
 dict(category='Quantizer',choice='RTN/per-channel symmetric; AdaRound or BRECQ',role='Transparent control plus learned PTQ',support='P028;P026;P030;P093',justification='Separates simple rounding from calibration-dependent optimization; BRECQ has documented low-bit behavior.',settings='W8/W4/W3/W2 with A32; head precision and first/last layer policy explicit; weight+activation as separate arm.',caveat='RTN implementation details matter; simulated INT3 does not establish hardware speedup.'),
 dict(category='Attack',choice='Loss, entropy, modified entropy; online/offline LiRA; RMIA',role='Basic controls and adaptive primary auditors',support='P024;P049;P086;P154',justification='Low-FPR attack quality and reference budget must be audited rather than assumed.',settings='Same access budget; matched quantizer/calibration regime; threshold selection independent of final audit labels.',caveat='Reference counts are total models, not per-example IN/OUT counts; report both.'),
 dict(category='Attack',choice='CompLeakSR/MR; label-only attack',role='Conditional access-model baselines',support='P127;P033;P092',justification='Required if claiming new paired/multiple-release attack or deployment robustness with labels only.',settings='Use only when corresponding access exists; equal queries and side information.',caveat='No first paired/low-FPR attack claim; deterministic PTQ of known weights is computable by the attacker.'),
 dict(category='Defense',choice='Early stopping/weight decay; DP-SGD; DP-SGD+PTQ',role='Utility-matched controls',support='P004;P040;P062;P132;P153',justification='Tests whether any measured privacy advantage exceeds ordinary regularization and an explicit formal guarantee baseline.',settings='Validation-selected grids; same data/pretraining; epsilon/delta accountant and clipping/noise details; public/disjoint calibration.',caveat='Empirical attacks do not prove DP; raw private calibration can invalidate a simple post-processing claim.'),
 dict(category='Metric',choice='TPR at 1% and 0.1% FPR; log ROC; AUROC secondary',role='Overall empirical vulnerability',support='P049;P086;P093;P127;P154',justification='Average accuracy alone obscures confident membership identification.',settings='Report observed FP/TP counts, confidence intervals and realized FPR at fixed thresholds.',caveat='0.01% is exploratory unless the independent nonmember count supports it.'),
 dict(category='Metric',choice='Group TPR/FPR; attack advantage; paired risk transitions; group accuracy/NLL',role='Main redistribution estimands',support='P032;P093;P121;P127',justification='Separate altered exposure from false-positive disparities and degraded utility.',settings='Common threshold plus separately reported group-calibrated thresholds; prespecified groups; permutation null; hierarchical uncertainty.',caveat='Worst-group maxima and estimated per-record risk are noisy; no zero-leakage conclusion from zero observed detections.'),
 dict(category='Metric',choice='Held-out accuracy/NLL; serialized bytes; measured latency/memory',role='Utility and deployment efficiency',support='P028;P080;P093;P153',justification='Useful deployment comparisons require held-out predictive performance and actual costs.',settings='Include scale/zero-point/head overhead; fixed hardware, batch size, warm-up and repeated timing.',caveat='Nominal bits and fake quantization do not imply realized memory or latency improvements.')]
save('recommended_benchmarks.csv',bench)
corrections=[
 ('Nobody has measured INT3 membership privacy.','Refuted','P124 pp6–8: GPTQ-3/HQQ-3 and 3-bit classifiers.','Retain INT3 as a condition; remove first-study claim.'),
 ('CompLeak is accuracy-only; low-FPR pairing is open.','Refuted','P127 Table3 and pp9–10 report TPR@0.1% FPR and paired/multiple releases.','Use CompLeak as mandatory close baseline.'),
 ('Fine-tuned NLP makes the proposal novel.','Refuted','P127 BERT/GPT-2 on SST-5; P124 quantized drug-discovery LM; P144 fine-tuned small LMs.','Use NLP only for external validity.'),
 ('Matching compressed reference models is uninvestigated.','Overbroad','P127 pp5,8 assumes matched compression and compresses shadows; P063 p9 deliberately uses FP shadows.','Study the controlled mismatch interaction, not the existence of adaptation.'),
 ('All gains are mostly accuracy loss.','Not established','P093 p6 and P153 pp5–6 explicitly distinguish utility from membership behavior.','Test held-out iso-utility hypotheses; do not assert a causal explanation in advance.'),
 ('All 2-bit quantization destroys utility.','Refuted as generalization','P093 uses W-only and head decoupling; P153 quantizes both W/A.','Keep configurations and tasks separate.'),
 ('Rounding/margin mechanisms and calibration effects are new.','Overbroad','P144 examines rare-token perturbations and calibration composition; P124 gives an MIS indicator.','Require a new, validated interaction or mechanism beyond existing analyses.'),
 ('PTQ calibration membership is unexplored.','Unresolved prior-art conflict','External E1 directly addresses this topic; primary text inaccessible.','Exclude discovery claim until primary source obtained.'),
 ('Aubinais paper is TMLR accepted.','Corrected metadata','P124 PDF p1 and PMLR v300 identify AISTATS 2026.','Cite AISTATS 2026 version; title differs from earlier preprint.'),
 ('Kulynych publication year is 2021.','Corrected metadata','P032 primary PoPETs record: 2022(1),460–480.','Use 2022 for published article; preserve original index year separately.'),
 ('Approximate prior PRISMA counts establish complete coverage.','Unsupported','Existing plan explicitly reconstructs approximate counts; current manifest has160 records/156PDFs.','Report exact local inventory; do not claim database completeness.')]
save('prior_plan_corrections.csv',[dict(original_claim=a,verdict=b,evidence=c,action=d) for a,b,c,d in corrections])
checks=[
 ('S2 probe','https://api.semanticscholar.org/graph/v1/paper/ARXIV:2512.15335?fields=title,authors,year,externalIds','HTTP429; API unavailable; no comprehensive S2 verification claimed'),
 ('Aubinais metadata','https://proceedings.mlr.press/v300/aubinais26a.html','Primary publication title/authors/AISTATS2026 verified against local PDF'),
 ('CompLeak metadata','https://www.usenix.org/conference/usenixsecurity26/presentation/li-na','Primary USENIX2026 record located; local full text used for results'),
 ('Bits for Privacy metadata','https://arxiv.org/abs/2512.15335','Primary arXiv title/authors located; local full text used for results'),
 ('PrivQNN metadata','https://arxiv.org/abs/2610.37488','Primary arXiv record located; local full text used for results'),
 ('RMIA metadata','https://proceedings.mlr.press/v235/zarifzadeh24a.html','Primary ICML2024 record verified'),
 ('Quantization fairness metadata','https://proceedings.mlr.press/v267/liu25au.html','Primary ICML2025 record verified'),
 ('DP disparity authors','https://proceedings.neurips.cc/paper_files/paper/2019/hash/fc0de4e0396fff257ea362983c2dda5a-Abstract.html','Primary NeurIPS2019 lists Bagdasaryan, Poursaeed, Shmatikov; local preprint lists two authors; version difference retained'),
 ('Subgroup MIA metadata','https://petsymposium.org/popets/2022/popets-2022-0023.php','Primary publication year2022 corrects local index2021'),
 ('Missing P060','https://cmsworkshops.com/ICIP2022/view_paper.php?PaperNum=3267','Primary conference record found; full text remains unavailable'),
 ('Missing P068','https://doi.org/10.1007/s00607-023-01180-y','Search located bibliographic records; no accessible full text obtained'),
 ('Missing P110','https://openreview.net/pdf?id=BZHrxFDSur','Primary PDF redirected to browser challenge; not read in full'),
 ('Missing P113','https://www.sciencedirect.com/science/article/abs/pii/S2214212625001322','Publisher abstract record located; no full text obtained'),
 ('E1 calibration membership novelty alert','https://openreview.net/forum?id=lL0RG6hq8D','Primary forum and PDF browser challenge; do not treat secondary numeric claims as verified'),
 ('E1 secondary discovery','https://acceptodds.com/papers/iclr2027-50697','Title/abstract/review mirror discovered; unresolved lead only; no quantitative finding imported')]
save('external_checks.csv',[dict(date='2026-12-10',check=a,url=b,outcome=c) for a,b,c in checks])
# Write later report body with generated tables and bibliography.
body='''# Research gap and proposal: low-bit quantization and membership privacy

**Evidence cut-off:** 10 December 2026. **Decision:** build a controlled study of *risk redistribution under weight-only post-training quantization*, with precision-adapted attackers and held-out utility controls. Do not center the paper on discovering INT3, paired-release attacks, or quantization-related privacy disparity in general: substantial prior art already exists.

**Coverage:** the supplied index contains **160 papers**, of which **156 have local full-text PDFs (3,268 pages)**. All 160 records are represented in the companion extraction table. All accessible PDFs received **selected substantive full-text review**, with depth varying by relevance and deeper review of the closest competitors. This is **not an exhaustive reading of every page or extraction of every detail from every paper**; supporting proofs and appendices were not uniformly reviewed. Exact inspected pages and fields that remain unresolved are recorded per paper. Four full texts remain unavailable. The two existing research documents are context, not scientific evidence. No experiments were run for this report.

**Evidence labels:** **Verified** means the stated claim is present in an inspected primary full text or directly computed from the supplied files; it does not mean its experiment was reproduced. **Interpretation** is our reading across sources. **Hypothesis/proposal** denotes an untested idea or a recommended experimental choice. **Unresolved** identifies missing or inaccessible evidence.

**Notation:** PTQ = post-training quantization; QAT = quantization-aware training; FP = full precision; MIA = membership inference attack; DP = differential privacy; TPR/FPR = true/false positive rate; AUROC = area under the receiver operating characteristic curve; NLL = negative log likelihood. W3A32 means 3-bit weights and 32-bit activations. LiRA and RMIA are the likelihood-ratio and robust membership-inference attacks cited in P049/P086.

## 1. Executive assessment

The current proposal needs a narrower novelty claim. **Verified:** Aubinais, Formont, Piantanida and Gassiat's *An Indicator of Membership Inference Security in Post-Training Quantized Models* explicitly evaluates GPTQ-3, HQQ-3 and 3-bit molecular classifiers, alongside membership attacks. This is the AISTATS 2026 paper, not an assumed TMLR article [P124, PDF pp. 1, 6–8]. Li, Gao, Hu, Kuang and Fu's *CompLeak* already evaluates single, paired and multiple compressed releases, reports TPR at 0.1% FPR, studies vulnerable samples and includes BERT/GPT-2 experiments [P127, Table 3, §§4–6, PDF pp.6–13]. Thus “INT3 has never been measured” and “low-FPR differencing remains unstudied” cannot support publication claims.

**Interpretation:** a more defensible question is whether a quantizer changes *which records and groups* remain exposed after controlling the attacker, utility and release conditions. This connects established subgroup-MIA methodology [P032], quantization-induced accuracy disparity [P016, P019, P101, P121], strong membership audits [P049, P086, P154], and the closest PTQ/compression studies [P093, P124, P127, P153]. These connections motivate the design; they do not prove an unexplored intersection.

**Recommendation:** make C1 the scientific question, C2 its audit infrastructure, and C3 a staged control experiment. Keep C4 as a separate contingent project. The strongest eventual result could be an increase, decrease, redistribution, or a well-powered null; do not write the “INT3 privacy knee” into the expected findings. Scientific value depends on a reproducible effect or a precise explanation of why a prior apparent effect disappears, rather than adding one bit width to an existing sweep.

## 2. Audit method, scope and access

The analysis starts from `metadata/papers.json` and `graphify-out/graph.json`. Each paper receives a stable P001–P160 key. Poppler extracted the PDFs into page-delimited text; the manifest records paths, page counts and SHA256 hashes. Three disjoint extraction batches inspected actual paper content. The lead analysis cross-checked the closest papers, evaluated graph relationships, and searched externally for specific novelty threats and publication records. This is a bounded corpus audit with targeted external searches, **not a registered systematic review, a new database-complete search, or independent human double screening**. Existing approximate PRISMA counts were not reused.

The extraction matrix distinguishes author-stated limitations from reader-inferred ones; a theoretical paper can legitimately have no empirical dataset. Missing details are explicitly retained rather than filled from neighboring papers. Findings are paraphrased, and evidence locators refer to **one-based PDF pages**, which may differ from printed page numbers. The source index's publication metadata is retained except for documented corrections. For example, the published Kulynych article is PoPETs **2022**, despite the index's 2021 year [P032; primary publisher record in `external_checks.csv`]. An arXiv DOI does not establish conference publication by itself.

The four unavailable full texts are:

| Key | Paper | Authors / year | Access limitation |
| --- | --- | --- | --- |
| P060 | Towards Model Quantization on the Resilience Against Membership Inference Attacks | Charles Kowalski, Azadeh Famili, Yingjie Lao, 2022 | Conference record verified; no accessible full text obtained. DOI 10.1109/ICIP46576.2022.9897681. |
| P068 | Membership inference attacks against compression models | Yong Jin, Weidong Lou, Yanghua Gao, 2023 | Bibliographic record available; no accessible full text obtained. DOI 10.1007/s00607-023-01180-y. |
| P110 | Privacy Risks and Memorization of Spurious Correlated Data | Chenxiang Zhang, Jun Pang, Sjouke Mauw, 2025 | OpenReview PDF redirected to a browser-verification challenge. |
| P113 | QL-PGD: An efficient defense against membership inference attack | Tuan D. Pham, Bao Dung Nguyen, Son T. Mai, Viet Cuong Ta, 2025 | Publisher abstract located; full text unavailable. DOI 10.1016/j.jisa.2025.104095. |

Their existence and relevance are recorded, but their detailed methods and findings cannot be treated as verified from full text. In particular, P068 and P113 could narrow adaptive-compression and defense novelty further. They are not silently excluded from the denominator.

External checks used exact-title searches and focused queries for quantization with “3-bit,” “subgroup,” “matched reference,” “matched utility,” and “calibration membership.” The Semantic Scholar API probe returned HTTP 429; a comprehensive automated S2/DOI audit was therefore **not performed**. Primary PMLR, USENIX, arXiv and PoPETs pages corroborated central bibliographic records. The external check log documents results and access failures.

**Unresolved novelty alert E1:** the search surfaced *The Calibration Set Is in the Checkpoint: How Release Geometry Governs Membership Leakage in Post-Training Quantization*, listed as an ICLR 2027 submission on a third-party mirror. Its [primary OpenReview record](https://openreview.net/forum?id=lL0RG6hq8D) and PDF were inaccessible behind browser verification. The [discovery page](https://acceptodds.com/papers/iclr2027-50697) is used only to flag possible prior art; its numerical results, authorship and methodological claims are not imported as verified findings. Consequently, this report does not claim that calibration-set membership is unexplored.

## 3. Literature landscape and Graphify evidence

**Verified graph inventory:** 162 nodes comprise 160 papers and two source documents. There are 1,101 citation edges, 1,266 keyword-overlap edges and 136 source-mention edges. These are different relationship types. A citation does not show agreement; shared keywords do not show a common experiment; a mention in the prior proposal is not independent corroboration.

The table below preserves Graphify's community assignments but counts **paper nodes only**. The existing Graphify report's 18-node disparity cluster and 12-node pruning cluster each include a source document; here they contain 17 and 11 papers. The communities are retrieval aids, not mutually exclusive scientific categories.

{{CLUSTERS}}

A citation-only, unweighted, undirected projection contains a 153-paper component and seven isolated papers. An isolated node can reflect incomplete indexing, not scientific isolation. Normalized betweenness highlights Abadi et al. [P004, 0.158], Shokri et al. [P006, 0.142], Aubinais et al. [P124, 0.069], Carlini et al. [P049, 0.067] and Yeom et al. [P008, 0.062]. These are **within-corpus structural statistics**, not measures of research quality or citation impact. `analyze_graph.py` records the exact calculation; no new Louvain clustering was claimed.

Three graph-guided connections matter for this proposal:

1. **Accuracy disparity → membership disparity:** P093 cites compression-disparity studies P016/P019; P121 cites P016/P019; P093–P121 is a keyword edge. This motivated examining both the fairness and privacy literatures. Their full texts concern different outcomes: disproportionate accuracy loss does not establish disproportionate membership exposure. The proposed study must measure both and apply subgroup-MIA null controls from P032.
2. **Quantization mechanism → attack adaptation:** P153 cites P124, P093, P127 and P086; P124 and P127 connect to P049/P086. Reading this connected neighborhood exposed both 3-bit prior art and adaptive compressed shadows. A graph summary alone would have missed those decisive experimental details.
3. **Fairness adjustment → multi-release inference:** P092's full text uses paired biased/fair model predictions and integrates LiRA. Together with CompLeak, this is adjacent prior art against treating every FP-minus-quantized feature as a new attack. The appropriate question is which additional information is actually available under each release process, not whether two outputs can be concatenated.

[Open the existing interactive Graphify graph](graphify-out/graph.html). The graph lacks an edge labeled “contradiction.” Contradictions below are **interpretations from the full texts**, not Graphify annotations. `graph_core_relationships.csv` retains the original provenance of the inspected edges; `graph_cross_cluster_citations.csv` makes the broader links reviewable.

### 3.1 What the closest papers establish

| Paper | Verified experimental/theoretical content | Implication for this project |
| --- | --- | --- |
| Famili & Lao, 2023, *Deep Neural Network Quantization Framework…* [P063] | Quantized target with full-bitwidth shadow models is explicit in §4.2, PDF p.9. Evaluation uses classification-style attack metrics. Tables 3 and 5 give different values for some nominal settings. | Reproduce the actual protocol before attributing reduced attack success to privacy. Precision mismatch is a concrete concern; do not combine inconsistent table entries into one effect size. |
| Zhang et al., 2025, *Bits for Privacy* [P093] | AdaRound/BRECQ/OBC; weight-only 4/2/1.58-bit; CIFAR-10/100/TinyImageNet; LiRA; test accuracy and TPR@0.1% FPR; head-precision ablations and 100-run low-bit variability. Calibration uses 1,024 training samples (§IV-A). | Strong direct comparator. Low-bit variability and final-layer precision are already investigated. Training/calibration membership roles require care. |
| Aubinais et al., 2026, *An Indicator…* [P124] | MIS indicator and asymptotic analysis; Gaussian-mixture and molecular tasks; GPTQ/HQQ including 3 bits; offline LiRA and low-FPR ROC; 3-bit molecular classifiers (pp.6–8). | Neither 3-bit privacy nor all quantization/privacy theory is new. The indicator's assumptions and empirical scope must not be promoted into a universal DP guarantee; §5 already proposes security-indicator/task-loss QAT as future work. |
| Li et al., 2026, *CompLeak* [P127] | Single/paired/multiple compression releases; classic-model INT8 QAT (§4.2), BERT/GPT-2 dynamic INT8 PTQ (pp.9–10); low-FPR evaluation; vulnerable-sample analysis; compressed shadows and DP experiments. | Mandatory close prior art for paired releases, adaptive shadows, sample-level analysis and NLP. Its training/compression operations must be matched before comparing results. |
| Fu et al., 2026, *Revisiting Privacy Risks…* [P153] | Eight attacks, six quantizers, W/A bit widths 2/4/6/8; four datasets; ResNet-18/MobileNetV2/MLPs; DP/dropout/adversarial regularization; appendix TPR@1% FPR. Main utility axis is training accuracy (§III-D, Fig.6). | A held-out utility-controlled study differs meaningfully from copying its bit sweep. Neither privacy-defense comparisons nor architecture sensitivity are new. |
| Liu et al., 2025 [P121]; Kulynych et al., 2022 [P032] | Quantization-induced accuracy disparities, gradient/Hessian Taylor analysis and augmentation mitigation [P121]; subgroup-MIA measurement and null-model methodology [P032]. | Connect these outcomes experimentally; do not infer one from the other. P032's null-model controls are necessary to distinguish risk from attack-estimation bias. |
| Kapelinski & Kreutz, 2026, *Not All 4-bit Quantizers Are Equal…* [P144] | Quantizer-specific PII leakage, calibration composition, rare-token/logit-margin effects, effective-bit matching and membership-related controls. | Generic calibration effects and rounding-to-margin explanations are occupied territory. PII extraction is not interchangeable with classifier membership risk. |

**Quantitative prior-art anchor (source-reported, not reproduced):** on VGG16/Mini-ImageNet, CompLeak Table 3 reports the strongest listed single-model baseline at 1.6% TPR for the original model and 1.3% for INT8, versus 81.0% for paired CompLeakSR1 with a random-forest meta-classifier, all at 0.1% FPR [P127, PDF p.7]. These numbers establish that low-FPR pairing is substantive prior art; they do not predict performance for deterministic weight-only PTQ or establish the same effect under different access or reference assumptions.

### 3.2 Apparent conflicts and their limits

**Privacy protection versus persistent leakage.** P063's conclusions arise under its attack and shadow assumptions. P093/P153 use different attack strengths, metrics and quantization settings. **Interpretation:** an attack can weaken because its calibration no longer matches the target, but this is a testable explanation, not a demonstrated explanation for every early result. Report source outcomes under their own protocols before testing a common protocol.

**Useful extremely low-bit models versus utility collapse.** P093 varies weight precision and the last layer; P153 varies both weights and activations. P093 reports that accuracy alone does not determine attack success, while P153's behavioral analysis also rejects an accuracy-only explanation. **Interpretation:** these observations do not support the old plan's blanket conclusion that protection is “mostly accuracy loss.” Nor do they prove the opposite. A controlled, held-out comparison is needed [P093, pp.5–7; P153, pp.4–8].

**Compression reduces single-release leakage versus increases joint leakage.** These can both hold because the adversary sees different releases, and QAT/fine-tuning can consume private data again [P127]. **Logical boundary:** if Q is a deterministic, publicly specified function of already released FP weights and public auxiliary data, the pair (FP,Q(FP)) contains no additional information for an unrestricted observer beyond FP. A stronger practical attack can still exploit the transformed representation. Private calibration, retraining, hidden exporter state or score-only access change that argument. This is a reasoning boundary, not a new theorem claimed by this project.

**Formal privacy versus empirical privacy.** DP training and randomized privacy mechanisms [P004, P074, P090, P132] address explicit distributions and accounting. Small measured attack success does not establish DP. Conversely, quantizing a DP model using only public data or DP outputs preserves its existing guarantee by post-processing; using raw private calibration data is an additional access that must be analyzed. Avoid the overbroad assertion that deterministic quantization can *never* output a private model: a constant output is private but usually useless. The defensible statement is that ordinary deterministic rounding supplies no general DP guarantee for arbitrary nonprivate training.

## 4. Research gaps and novelty decisions

{{GAPS}}

The evidence supports rejecting broad novelty claims more strongly than certifying any “genuinely unexplored” idea. **No candidate receives a proof of global novelty.** G1–G3 are bounded, potentially publishable gaps in the inspected experimental coverage. G4 remains unresolved because of unavailable competing material. G5–G6 are occupied territory. This distinction is deliberate: a large local corpus is not the whole literature.

The feature-by-feature comparison in `research_analysis/tables/closest_prior_art_comparison.csv` names the checked sections for P032/P063/P093/P121/P124/P127/P153 and distinguishes established components from the exact interaction not located there. A combination of known techniques alone may still be incremental: a publishable claim needs a reproducible substantive phenomenon, a mechanism predicting held-out effects, or a consequential correction of a prior conclusion.

The complete correction ledger is `prior_plan_corrections.csv`. Do not reuse the earlier plan's proposed abstract or related-work conclusion without incorporating those corrections.

## 5. Four candidate contributions

{{CONTRIBUTIONS}}

**Recommended combination:** C1 as the scientific contribution, C2 as a required validity check, and a limited C3 control. A paper whose only novelty is C2's precision matrix would probably be incremental; adding all four directions would dilute causal interpretation and consume an unbounded budget. C4 should proceed only after the missing calibration paper is obtained and its overlap is resolved.

For C1, the testable improvement over existing evaluation is an estimate of *quantization × group* effects with measured false positives and uncertainty, rather than another aggregate privacy–accuracy scatterplot. For C2, success is a reproducible demonstration of when mismatch changes conclusions, including a null result. For C3, success is a fair frontier comparison; it need not show PTQ beating DP. For C4, success is correct attribution to training or calibration, conditional on a remaining contribution beyond E1.

## 6. Benchmarks, baselines and experimental settings

{{BENCHMARKS}}

**Shared-dataset rule:** use the extraction-derived `dataset_overlap.csv` to locate shared benchmark families, then reproduce the exact split, label processing and model recipe. A shared dataset name alone does not establish a fair comparison. CIFAR-100 directly connects P093 and P153; CIFAR-10 connects the PTQ privacy, strong-MIA and quantization-fairness lines. TinyImageNet and Mini-ImageNet must remain separate. Dataset counts in the overlap table are derived from the extracted *datasets* field, not from occurrences in reference lists. They include dataset families described in surveys as well as experiments; they are not counts of independent original evaluations. Use the direct empirical anchors above for fair-comparison choices.

Do not pool percentage improvements across these studies into a meta-analysis: architecture, training set size, attack access, bit allocation, calibration data, endpoint and uncertainty differ. Reproduce chosen anchor settings, then introduce a standardized experimental arm. Historical numbers and standardized-arm numbers must be plotted separately.

## 7. Final recommended direction

**Proposed title:** *Who Remains Exposed? Utility-Controlled Membership Privacy Audits of Low-Bit Post-Training Quantization.*

**Problem statement:** deployment decisions based on average test accuracy and aggregate membership-attack success may fail to reveal whether quantization changes exposure unevenly across records and groups. Existing sources separately establish subgroup MIA, compression-related accuracy disparity, quantizer-specific leakage and joint-release risks. The proposed test is the controlled redistribution of *training-membership* risk under weight-only PTQ after adapting the attacker and accounting for utility; this exact controlled interaction was not located in the inspected sections [P032, P093, P121, P124, P127, P153].

**RQ1:** At prespecified FPRs, how does W8/W4/W3/W2 PTQ change aggregate and group-specific membership detection relative to the same FP checkpoint?

**RQ2:** How much of that change survives precision-matched references, matching the calibration regime, and a fixed attack budget?

**RQ3:** Are the remaining differences explained by lost predictive utility, or do they persist in validation-selected overlapping utility bands against early stopping, regularization and, if affordable, DP-SGD?

**RQ4:** Which prespecified group or record properties predict exposure transitions across precision, and do those relationships replicate on a second dataset and target seed? Freeze all primary groups and record IDs before analyzing target or quantized outputs. Use class labels or a difficulty proxy from a disjoint public model, or an OUT-reference procedure that excludes each assessed record and is shared across precisions. Hiding membership labels alone does not prevent target-loss-based groups from being affected by membership and quantization. Target-derived groups are secondary descriptive analyses, not independent causal strata; difficulty is not automatically a memorization estimator.

**Hypotheses, not findings:** H1—aggregate and group leakage need not move together; H2—some apparent privacy gains disappear under adaptation; H3—utility matching attenuates some differences; H4—the change from 4 to 3 bits differs across the prespecified methods/tasks. A finite grid can test those interactions, not establish or exclude a universal threshold. Test alternatives in both directions and report unsupported hypotheses plainly.

**Methodology:** controlled computational experiments with paired FP/PTQ checkpoints, common membership splits, predefined groups, independent attack development and final audit, repeated target models and strong attack baselines. A paired transformation isolates the quantizer for a fixed trained model. A separate validation-selected comparison estimates performance at similar utility; because it changes training or regularization, it is not the same causal estimand. Do not mix these two analyses.

**Expected contributions are artifacts and estimates, not predicted outcomes:** a documented PTQ privacy audit matrix; corrected baselines for precision adaptation; estimates of group and record-risk changes with uncertainty; and, conditionally, a held-out utility/efficiency comparison. Publication strength depends on effect size, robustness, reproducibility and clear separation from CompLeak, the MIS-indicator paper and subgroup-MIA literature. No acceptance probability or venue fit is asserted.

## 8. Detailed experimental roadmap

### Stage A — Evidence and implementation lock

1. Reproduce one P093 setting and one P153 setting using their own W/A conventions and data recipes. Record any code/version mismatch. Obtain P068/P113 before making adaptive-compression/defense priority claims; obtain E1 before promoting C4. Record that failures to reproduce are findings about the implementation comparison, not proof that the published result is false.
2. Pin datasets, preprocessing, split IDs, libraries, quantizer commits and exported checkpoint hashes. Preserve model training provenance and every calibration record ID. Verify exact membership and deduplicate before splitting.
3. Unit-check quantizer ranges, clipping, scales, zero points, rounding and first/last layer rules. Separate WbA32 from WbAb. Compare simulated and exported inference where kernels exist; label unsupported INT3 as simulation. Do not promise speedup from fake quantization.

**Deliverable:** reproduction sheet and an executable protocol, with deviations from each anchor paper explicit. **Gate:** attack and quantization sanity checks pass before comparing privacy.

### Stage B — Small feasibility pilot (budget not yet fixed)

Use CIFAR-10/ResNet-18, FP plus W8/W4/W3/W2 RTN, and one learned quantizer at W4/W3. Start with three target seeds and 8–16 total reference models to test plumbing, then evaluate attack sensitivity as the pool grows. These counts are planning choices, not evidence that the attack has converged. Record per-model training time, peak memory, quantizer-fit time, inference throughput and score-storage size.

RMIA and simple scores provide inexpensive pilot checks; they do not automatically replace a better-powered LiRA in final claims. Reuse FP reference checkpoints for deterministic PTQ variants, but fit each calibration-dependent reference transform appropriately. Report the number of IN and OUT references per candidate, not just the total pool size. A 64-model half-inclusion pool gives roughly 32 IN and 32 OUT models per candidate, not 64 of each.

**Deliverable:** measured cost model and attack power/uncertainty curve. **Gate:** choose the final reference count and number of targets from measured stability and precision; do not lock to “900 GPU-hours.”

### Stage C — Standardized data roles and threat models

A feasible *proposed* CIFAR protocol partitions the 50,000 training records into a 40,000-record membership universe U and 10,000 development records. Each target trains on a balanced random half of U: 20,000 members and 20,000 nonmembers. Partition development records into 1,024 PTQ calibration records, 3,976 utility/model-selection records and 5,000 attack-threshold records. The official 10,000 test records remain untouched for final predictive utility. This differs from common 25,000-member protocols; keep the historical reproduction arm separate. Use identical partitions for every FP/PTQ comparison.

Final target membership labels are unavailable to attack development. For learned attack hyperparameters, create separate shadow development targets and folds, then freeze them. The 5,000 threshold records are excluded from target training and PTQ calibration. For online LiRA, however, they must have both IN and OUT reference scores just like audited candidates: construct reference inclusion schedules over U plus the threshold pool, keeping each reference training set at 20,000 records and distributing inclusion as evenly as possible. With 45,000 candidate records this gives about 28 IN and 36 OUT references per record in a 64-model pool, not a half-inclusion design. Record actual counts and class balance, and validate the reference-population approximation on held-out shadow targets. An alternative is to calibrate thresholds on separate shadow-target audits with an identical inclusion design. Offline LiRA and RMIA may use all-OUT calibration references where their scoring rules require them. In every case, the same attack scoring rule must apply to threshold and audit records; do not calibrate an online-LiRA score on records lacking IN references. If thresholds are instead chosen on the final ROC, report that as an audit ROC summary, not a deployable preselected decision rule.

Main threat model: fixed-access, score-query attack on the quantized target; known training recipe and quantizer family, controlled reference-data knowledge. Separate secondary arms for labels only, released weights, and paired/multiple releases. Do not mix scores from a stronger-access arm into a weaker-access claim. Data-independent RTN is an important negative control for calibration membership. Calibration composition and calibration-record membership are separate variables. Auxiliary-set membership audits already appear in P035 (§5.3) and P036 (reference data, PDF p.7); calibration overfitting is already examined in P114 (§5.3). Neither fact alone establishes the narrower factorial result proposed here.

```mermaid
flowchart LR
  U[Membership universe] --> TR[Fixed target training subset]
  TR --> FP[Full-precision checkpoint]
  FP --> Q[Weight-only PTQ variants]
  CQ[Separate PTQ calibration set] --> Q
  U --> REF[Balanced reference training pool]
  REF --> RF[FP and quantized reference scores]
  FP --> AU[Paired membership audit]
  Q --> AU
  RF --> AU
  TH[Separate attack threshold data] --> AU
  TH --> REF
  AU --> OUT[Overall and group TPR / FPR with uncertainty]
  TE[Untouched utility test set] --> UT[Predictive utility comparison]
  FP --> UT
  Q --> UT
```

### Stage D — Controlled audit and ablations

Use CIFAR-100 and CIFAR-10 with ResNet-18 first. For each frozen FP checkpoint, construct RTN at 8/4/3/2 bits and learned PTQ at the most informative 4/3-bit conditions selected on development data. Expand learned PTQ to 2 bits only if utility remains interpretable. Keep activations FP in the main arm. Make last-layer FP/INT8/full-low-bit policies an explicit ablation because P093 already shows their relevance.

Cross target precision with FP versus matched reference precision; extend to a full precision grid only if the pilot finds meaningful mismatch. Use loss/entropy controls, online/offline LiRA and RMIA under equal access. For paired-release claims, add CompLeak-style joint features and matched compressed shadows. Attack selection and score orientation use development data; below-chance AUROC is not automatically privacy protection. Report all preregistered attacks as well as the strongest validation-selected attack. Do not select the winning attack using final target labels.

Repeat across target seeds and calibration draws. Add MobileNetV2 only after the first architecture is stable. To claim architecture dependence, run both architectures on the same datasets; ResNet-18/CIFAR-100 versus MobileNetV2/CINIC-10 alone confounds architecture with dataset [P153]. Prespecified controls include unchanged FP identity transform, shuffled membership labels, public/disjoint calibration, and different training-regularization strengths. P119 motivates holding the training schedule/checkpoint history fixed when isolating quantization.

### Stage E — Estimands and uncertainty

Primary overall endpoint: TPR at nominal 0.1% FPR, with observed false-positive counts, realized FPR and confidence intervals. Include 1% FPR; 0.01% remains exploratory unless sample size supports it. Under a conditional independent-Bernoulli approximation for a fixed target, reference pool and threshold, with 20,000 nonmembers expected false positives are 20 at 0.1% and only 2 at 0.01%. The corresponding binomial relative counting uncertainty is large (approximately 22% and 71% standard error relative to the rate). The 5,000-point threshold pool contains only five expected tail events at 0.1%; report threshold uncertainty rather than treating its quantile as exact. Zero observed false positives has a nonzero upper confidence bound (roughly 3/N at 95% confidence).

For groups, report both (a) TPR and FPR at a common global threshold and (b) TPR at independently calibrated group thresholds where data permit. A higher group TPR at a much higher group FPR is not evidence of a more powerful membership attack. Predefine pooled-class groups for low-FPR analysis. CIFAR-100 classes have roughly 200 nonmembers under the proposed balanced protocol, so class-specific 0.1% FPR is not statistically resolved. At group sizes near 2,000, use 1% as the principal group tail endpoint, report the counts and retain uncertainty. Do not silently extrapolate a fitted tail to create 0.1% precision.

For deployment interpretation, also report positive predictive value under stated hypothetical membership priors π (for example 1%, 10%, 50%), using PPV = π·TPR / [π·TPR + (1−π)·FPR] [P154]. These are sensitivity scenarios, not measured real-world prevalence.

Define the global-threshold contrast Δ_g^global(b)=TPR_g(Q_b;τ_b)−TPR_g(FP;τ_FP), where τ_b and τ_FP target the same overall FPR but can yield different group FPRs. Separately define Δ_g^equal-FPR using group-specific thresholds τ_b,g and τ_FP,g calibrated to the same group FPR, only where sample size permits. Applying one identical numerical threshold to different raw score scales is merely a score-shift diagnostic unless the scales have a common meaning. Report aggregate Δ, the range of group contrasts, group FPR, group accuracy/NLL and a prespecified interaction test. Apply P032-inspired permutation/null controls; P075's group-conditional calibration work is additional methodological prior art, not a new guarantee supplied by this proposal. Correct exploratory multiple group comparisons or label them exploratory.

For individual records, report paired transitions in detection (detected by both / FP only / PTQ only / neither), rank correlation of attack scores, and overlap of predefined top-risk sets. One observed score is not a population probability of exposure. Estimate stability using repeated targets/reference pools; avoid calling changes “privacy improvements for person x” from one model. A fixed example repeatedly evaluated across seeds is not an independent new person.

Separate conditional uncertainty for fixed target/reference/threshold choices from marginal variation over training and attack construction. Records reused across targets and references shared across audits induce crossed dependence: preserve record identities across targets in paired two-way cluster resampling (record and target), and independently repeat reference pools and calibration/threshold draws where feasible. State which uncertainty sources remain conditional when replication is unaffordable. Do not treat a naive nested bootstrap or binomial interval as the entire uncertainty budget. Report conditional binomial FPR intervals with their independence assumptions and acknowledge selection when displaying maxima across groups. Use the disjoint pilot to choose the number of targets, then freeze the minimum meaningful group effect, tail-precision target, primary interaction and attack-budget stability criterion before the final audit. Three or five seeds alone do not guarantee adequate power.

### Stage F — Utility and defense comparison

First compare each quantizer with its exact FP parent. Then construct a separate validation-selected frontier using early stopping and weight decay; add DP-SGD only when resources support fair tuning. Use a prespecified held-out accuracy tolerance (a provisional one percentage point, refined before final audit) and report uncertainty, NLL and group utility alongside accuracy. No overlap means “not comparable at this utility,” not an extrapolated advantage. Matching average utility does not match all subgroup utilities.

For the P153 reproduction retain its ε ∈ {1,5} conditions. For a standardized extension, a provisional ε ∈ {1,2,4,8}, δ = 10⁻⁵ grid can be evaluated subject to pilot cost; this is a proposed grid, not a guarantee of useful accuracy. Precommit the accountant and tuning policy. For DP, record sample rate, clipping norm, noise multiplier, steps, accountant, delta, achieved epsilon, preprocessing and pretraining provenance. Match architecture where feasible; if DP needs a normalization change, include the corresponding nonprivate architecture control. Use public calibration or explicitly account for private calibration. An independent, disjoint private calibration set may preserve the guarantee for the original training records, but it does not thereby protect calibration records; state the protected population. DP+PTQ preserves a guarantee only under its actual data-flow conditions. Empirical attack scores and formal epsilon/delta must appear in separate columns.

### Stage G — Expansion, stopping and reproducible release

Use measured pilot costs rather than a fixed hardware promise:

T_total ≈ Σ_unique-trained-models T_train + Σ_quantizer-transforms T_quantize + Σ_query-batches T_query + T_analysis.

Count every DP tuning run among the unique trained instances. Count a reused FP checkpoint once, even if it supplies many precision cells; count each learned quantizer fit and each distinct query batch separately.

Distinguish measured runtime from analytical or hardware-model estimates: P132's FP4 speedup is an estimate in the inspected supplement (PDF p.10), not a measured FP4 runtime. Count learned quantizer optimization for every transformed reference model; it is not free merely because no new FP training is needed. Report wall time, GPU-hours, peak RAM/VRAM, storage and failed runs. A minimum defensible study prioritizes two datasets, one architecture, one transparent and one learned PTQ method, well-powered attacks and group uncertainty. A larger budget adds a second architecture, DP frontiers and a tabular or NLP replication. It does not justify prematurely combining unlearning, extraction, photonic hardware and training membership into one outcome.

Stop or narrow if (i) reference-budget changes reverse conclusions, (ii) groups have insufficient negatives, (iii) learned PTQ destroys utility in the target setting, (iv) no iso-utility overlap exists, or (v) new primary prior art subsumes the proposed contribution. A controlled null with confidence intervals can be the final result. Archive splits, manifests, configurations, score arrays or privacy-preserving aggregate derivatives, seed lists, checkpoints where permitted, and one script generating every table/figure. Keep proposed analyses separate from post hoc discoveries.

## 9. Limitations and integrity statement

The corpus was collected before this audit and reflects its original search and availability biases. All records were included in coverage accounting, but inaccessible texts and unreviewed proof/appendix details limit completeness. Keyword clusters inherit the graph builder's choices and can overweight generic themes; citation missingness prevents using absent edges as evidence of novelty. Targeted web checks cannot establish global absence of prior work. Metadata outside the central corroborated sources is not uniformly publisher-verified, and no comprehensive retraction-status audit was performed.

Paper-reported results have not been reproduced. Some fields remain explicitly unresolved after section review; those limitations belong in the evidence table, not hidden in a confident summary. Claims about “first,” “best,” “guaranteed privacy,” a universal bit threshold or expected acceptance are not supported by this audit. The central recommendation is a research hypothesis with a falsifiable plan.

AI tools assisted full-text extraction, graph analysis, source checks, comparison and drafting. Multiple AI roles are not independent human reviewers. Human authors should inspect the cited source passages and approve the final protocol before using the analysis in a manuscript. Proposed membership experiments concern models and data under the researcher's authorized control; results should be reported without exposing individuals' sensitive membership or raw private records. No institutional authorization is implied by this document.

## 10. Supporting artifacts

- `research_analysis/tables/paper_comparison.csv`: one record per indexed paper, including read scope, evidence locators, all requested extraction fields and missingness.
- `research_analysis/tables/research_gaps.csv`: specific gaps, supporting papers, occupied territory and validation requirements.
- `research_analysis/tables/closest_prior_art_comparison.csv`: feature-by-feature comparison with bounded reading scopes.
- `research_analysis/tables/proposed_contributions.csv`: four candidates, implementation, conditional novelty, comparisons and risk.
- `research_analysis/tables/recommended_benchmarks.csv`: datasets, models, methods, metrics and caveats.
- `research_analysis/tables/dataset_overlap.csv`: shared extracted dataset families and linked paper keys; `dataset_usage_evidence.csv` retains exact extracted contexts.
- `research_analysis/tables/experimental_roadmap.csv`: staged work, artifacts and decision gates.
- `research_analysis/tables/search_log.csv`: exact targeted web search strings.
- `research_analysis/tables/graph_*.csv`: clusters, centrality, cross-cluster citations and preserved core edge evidence.
- `research_analysis/tables/prior_plan_corrections.csv`: claims corrected by primary full-text inspection.
- `research_analysis/tables/external_checks.csv`: targeted primary checks and unresolved access issues.
- `research_analysis/corpus_manifest.json`, `REVIEW_PROTOCOL.md`, scripts and per-batch findings: provenance and reproducibility.

## 11. Relevant references

Stable keys link all tables to the source manifest. Years below identify the cited indexed/published version, with P032 corrected to its published 2022 year. Version-specific differences remain in the extraction notes. These entries are the most relevant sources for the argument and roadmap; the full 160-record bibliography is in `paper_comparison.csv`.

{{REFERENCES}}
'''
clusters=list(csv.DictReader(open(T/'graph_clusters.csv')))
body=body.replace('{{CLUSTERS}}',md(clusters,[('name','Graphify cluster'),('papers','Papers'),('accessible','Local full texts'),('top_cited','Within-corpus anchors')]))
body=body.replace('{{GAPS}}',md(gaps,[('gap_id','ID'),('question','Question'),('supporting_papers','Supporting sources'),('remaining_gap','Remaining issue'),('novelty_status','Novelty assessment')]))
body=body.replace('{{CONTRIBUTIONS}}',md(contributions,[('id','ID'),('proposal','Proposed contribution'),('potential_novelty','Potential novelty'),('improvement','Improvement'),('feasibility','Feasibility'),('risk','Main risk')]))
body=body.replace('**Recommended combination:**', '\n\n'.join('### '+c['id']+' — '+c['proposal']+'\n\n**What existing work misses:** '+c['misses']+'\n\n**What to implement:** '+c['implementation']+'\n\n**Validation:** '+c['validation'] for c in contributions)+'\n\n**Recommended combination:**')
body=body.replace('{{BENCHMARKS}}',md(bench,[('category','Type'),('choice','Recommendation'),('support','Prior literature'),('justification','Why'),('caveat','Boundary')]))
keys=sorted(set(re.findall(r'(?<![A-Za-z0-9])P\d{3}(?![0-9])',body)))
refs=[]
for k in keys:
 if k not in P:continue
 p=P[k];year=2022 if k=='P032' else p['year'];url=p.get('url') or ('https://doi.org/'+p['doi'] if p.get('doi') else '')
 if k=='P124':url='https://proceedings.mlr.press/v300/aubinais26a.html'
 title=p['title']; authors='; '.join(p['authors']); authors='Eugene Bagdasaryan; Omid Poursaeed; Vitaly Shmatikov' if k=='P012' else authors; doi=(' DOI: '+p['doi']+'.') if p.get('doi') else ''
 local=f' [Local PDF]({p["local_path"]}).' if p.get('local_path') else ' **Full text unavailable.**'
 local += ' Published NeurIPS author list verified; the locally inspected arXiv version lists Bagdasaryan and Shmatikov only.' if k=='P012' else ''
 refs.append(f'- **{k}.** {authors} ({year}). *[{title}]({url})*. {p.get("venue","Venue not verified")}.{doi}{local}')
body=body.replace('{{REFERENCES}}','\n\n'.join(refs))
(R/'RESEARCH_GAP_AND_PROPOSAL.md').write_text(body)
print('report words',len(body.split()),'references',len(refs))

# Devil's Advocate Report — Checkpoint 3

**Verdict: REVISE (targeted revisions; the central research direction remains defensible).**

Reviewed artifact: `RESEARCH_GAP_AND_PROPOSAL.md`, SHA256 `4bf8ef72744a21bddb7bf71136deb6a2db0d9102cf51fa4fd7b4037d1aa80dd6`. Line numbers below refer to that reviewed snapshot. This is a separate AI review using the deep-research Devil's Advocate role, not an independent human review or independent replication. No external cross-model review was performed. The review inspected the report's argument and roadmap and cross-checked the batch-3 primary evidence. It did not independently repeat every graph calculation or verify every source outside that batch.

## Strongest version of the proposal

A well-controlled computational study could establish whether weight-only PTQ changes membership exposure unevenly across predefined groups after accounting for attack adaptation and utility. This has a plausible scientific payoff even if aggregate leakage decreases or the final result is a precise null. The report correctly rejects broad INT3, paired-release and generic subgroup novelty, separates inference from findings, preserves inaccessible sources, and distinguishes deterministic post-processing from additional private-data access. Its staging and sample-size discussion are considerably stronger than a simple precision sweep.

## Critical issues

No irremediable critical flaw was identified. The protocol error below must be fixed before implementation, but it does not invalidate the choice of research question.

## Major issues

### M1. The threshold-pool design does not support online LiRA as written

- **Type:** Method.
- **Location:** Stage C, lines 219–221; Stage D online/offline comparison, line 247.
- **Problem:** All 5,000 threshold records are excluded from every reference training set. Online LiRA needs IN and OUT reference score distributions for the record being scored. These threshold records therefore have no IN observations, whereas audit-universe records have both. This is not merely a reference-distribution approximation: the same online score is undefined without another construction.
- **Impact:** Calibrated nominal FPR and online/offline comparisons could be based on different score rules or an unreported fallback, invalidating the primary decision-rule comparison.
- **Correction:** Keep threshold records out of final target training and PTQ calibration, but permit balanced IN/OUT inclusion in reference models under the same sizes, counts and recipes as audit candidates. Alternatively, learn frozen thresholds from separate development target/shadow audits that use the identical inclusion design. Keep an all-OUT construction only for an attack that actually supports it. State online versus offline attacker knowledge explicitly. Verify that incorporating threshold records does not alter reference training size or reference distribution relative to the selected protocol.

### M2. Reading coverage is still too broadly described

- **Type:** Evidence and scope.
- **Location:** Opening coverage paragraph; section 2; section 9, lines 281–283.
- **Problem:** Saying that the 156 PDFs were inspected at the level of “methods, results, discussion and relevant appendices” can imply that these components were all reviewed for every paper. Batch 3 actually contains selected substantive-page review for most supporting papers, with some requested fields explicitly not extracted. For example, P072 has an audited method/experiment description but no extracted numerical privacy lower bound; several papers lack reviewed future-work passages. The caveat about not verifying every line/proof is weaker than this actual coverage limitation.
- **Correction:** Use: “Every indexed record was inventoried; all accessible PDFs received selected substantive full-text review, with depth varying by relevance. This is not an exhaustive full-text extraction of every requested field from every paper. Exact pages and unresolved fields are recorded in the CSV.” Report the unavailable four separately. Do not state that the user's exhaustive reading requirement has been completely fulfilled. This does not mean the work was abstract-only; the selected pages are substantive primary text.

### M3. Categorical absence statements exceed bounded coverage

- **Type:** Evidence and novelty.
- **Location:** C1 “What existing work misses,” line 120; C2, line 128; final problem statement, line 183.
- **Problem:** The surrounding report is careful, but these sentences still state that existing work does not establish a targeted interaction. Selected-section coverage, incomplete competing full texts and targeted rather than exhaustive external search cannot establish that absence. The closest studies already contain vulnerable-sample analysis, compressed shadows and group-aware attack methodology.
- **Correction:** Say “We did not locate this exact controlled interaction in the inspected sections” and retain the specific conditions. Before elevating C1 to a manuscript novelty claim, add a feature-by-feature comparison against P032/P093/P121/P124/P127/P153, identifying which table/section was checked for each proposed interaction. A protocol combination alone may remain incremental; require either a reproducible substantive phenomenon or a falsifiable mechanism explaining disagreement.

### M4. Difficulty groups can be endogenous even without membership labels

- **Type:** Method and selection bias.
- **Location:** RQ4, line 191; C1 grouping and Stage E.
- **Problem:** “Difficulty is estimated without using the final target membership label” is necessary but insufficient. Difficulty estimated from the final target's loss, confidence or quantized outputs is affected by training membership and/or quantization even if the binary membership label is hidden. Re-forming groups by precision could manufacture apparent risk redistribution through changing group composition.
- **Correction:** Freeze primary groups before target/quantization analysis. Use classes or difficulty scores from a public model trained on disjoint data, or a clearly defined OUT-reference procedure that excludes each assessed record and is shared across all precisions. Preserve the same record IDs per group. Target-derived groups may be secondary descriptive analyses, labeled as such, with selection handled separately. Do not call the proxy an intrinsic or causal property without further justification.

### M5. Uncertainty needs a crossed rather than only nested dependence plan

- **Type:** Statistical method.
- **Location:** Stage E, lines 253 and 261.
- **Problem:** A target-then-example bootstrap is not automatically appropriate when the same finite universe is reused across targets and the same reference pool supplies many attack scores. Records, target seeds, reference pools and calibration draws are partly crossed; some targets can also share the same trained references. A naive nested resample can omit shared-source variation. “20,000 independent nonmembers” is therefore too unconditional.
- **Correction:** Distinguish conditional uncertainty for a fixed target/reference pool from marginal variability over repeated training. Preserve record identities across targets in a paired/crossed resampling scheme, or use an explicitly justified random-effects/cluster analysis; independently replicate reference pools where feasible. Treat binomial FPR intervals as conditional approximations whose independence assumptions are stated, not the entire uncertainty budget. The existing caveat that three or five seeds are insufficient is appropriate.

## Minor issues

1. **Define two group contrasts explicitly.** At line 257 distinguish the global-threshold contrast from the equal-group-FPR contrast; specify whether `tau_b` is global or group-specific. A shared numerical threshold across different raw scores is primarily a score-shift diagnostic unless the score scale has a common meaning.
2. **Cost formula may double-count reused training.** Line 273 sums target/reference training over cells, while the design reuses FP checkpoints across bit-width cells. Define unique trained-model instances separately from quantizer transformations and queries. This is an accounting issue, not an infeasibility finding.
3. **Power and stopping criteria should be fixed after a disjoint pilot.** The report appropriately defers reference counts to a pilot. Freeze the minimum meaningful group effect, tail precision target and primary interaction before the final audit. Explain how attack-budget stability is judged without selecting on final results.
4. **Do not turn below-chance AUROC into privacy protection.** For any use of P144 or LLM attack results, score direction should be selected on attack-development data, not the final target. The main report avoids quoting the .22 result, but supporting tables should retain this caveat.
5. **Keep exact bibliography corrections visible.** P159 is Jean Die as printed on the thesis title page, not four authors parsed from a catalog string. P003's preprint and conference version years differ. Version-specific citation metadata should follow the cited artifact rather than silently mixing versions.

## Source-fidelity checks

| Check | Result |
|---|---|
| P063 full-precision shadow mismatch and table inconsistencies | Accurately represented; do not generalize mismatch as the proven explanation for all results. |
| P093 training-derived calibration; weight-only precisions | Accurately represented. |
| P153 training-accuracy utility axis; rejection of accuracy-only explanation | Accurately represented. |
| P144 calibration composition and rare-token/margin prior art | Accurately represented and appropriately separated from membership inference. |
| DP post-processing boundary and private calibration | Correctly qualified in the report. |
| Deterministic FP plus public quantization release boundary | Sound reasoning and labeled as a boundary, not a novel theorem. |
| 20 expected false positives out of 20000 at .1%; 2 at .01% | Arithmetic correct; independence/conditioning needs the M5 qualification. |
| CIFAR-100 class-level rare-FPR feasibility | Correctly identifies the sample-size limitation. |
| Global novelty | Appropriately unproven overall, but tighten the categorical local sentences identified in M3. |

## Strongest counter-argument

“The proposed paper may be a careful recombination of known subgroup MIA, calibration, compressed-shadow and utility-control techniques. Once attack strength and predictive utility are controlled, the remaining redistribution may be sampling noise, ordinary class-difficulty variation, or a property already covered by CompLeak or the MIS-indicator study. Additional bit widths and more detailed plots alone do not make a new scientific contribution.”

The best response is a prespecified interaction with independent group definitions, stable low-FPR evidence, a matched null, and either a mechanism predicting held-out effects or a clear correction of a consequential prior conclusion. It is not to promise a favorable effect in advance.

## What remains missing

- Exhaustive extraction of every requested field from every accessible paper; current scope is explicitly bounded.
- Primary full texts for the four unavailable corpus entries and the calibration-membership competitor.
- An operational online-LiRA threshold design under the proposed split.
- Frozen group-construction and crossed-dependence inference procedures.
- Measured training/quantization cost and a power-based final target/reference count.
- Experimental evidence: this document is a proposal, not a result.

## Stress tests

| Test | Result |
|---|---|
| Remove the strongest direct comparator | The problem remains motivated by several sources, but novelty weakens without the complete close-prior-art comparison. |
| Reverse the hypothesis: no privacy benefit or redistribution remains | Credible; the proposal explicitly permits a well-powered null. |
| Move from CIFAR to demographic or LLM privacy | Generalization is not established; the report appropriately calls these extensions rather than consequences. |
| Does the study matter? | Yes if it changes a deployment conclusion, identifies stable concealed group risk, or explains a prior methodological artifact; not merely because the matrix is large. |
| Does the study fit feasible compute? | Plausible after staging and reference reuse, but not yet measured. |

**Disposition:** Address M1–M5 in the report/protocol and keep the scope limitation explicit. The final recommendation can then stand as a bounded, evidence-informed research plan. No manuscript-level novelty certification is supplied by this review.

## Response and disposition log

The lead reviewer proposed revising Stage C so threshold records remain excluded from final targets and PTQ calibration but may participate in IN/OUT reference training. A combined 45,000-record reference universe with 20,000-record training sets yields roughly 28 IN/36 OUT observations per record in a 64-model pool, rather than 32/32; achieved counts and transfer assumptions will be reported. A separate development-target audit is an alternative.

[DA-DECISION: Score 5/5 | ACTION: Concede M1 subject to applying revision | REASON: Explicit IN/OUT references make the online score well-defined for threshold records, while preserving fixed training size and documenting the changed inclusion rate.]

This accepts the proposed correction on its merits; the reviewed snapshot itself remains unchanged. M2–M5 remain revision requests until the corresponding text/protocol is updated.


## Targeted revision verification — 2026-12-10

Rechecked revised report SHA256 `7d934e84c2d7e4753c37f833375d961f714e7e94c5667d6ef315c32ec838bd1c`. This verification read the coverage declaration, gap/contribution argument, RQ4, Stages A–G and the closest-prior-art feature table; it did not independently revalidate all other batches, bibliography, graph calculations, proofs or external search coverage. The initial snapshot critique remains above as an audit trail.

| Issue | Revision observed | Disposition |
| --- | --- | --- |
| M1 | Stage C supplies IN/OUT reference participation to online-LiRA threshold records, fixes reference training size, states actual-count reporting and shadow-transfer validation, and distinguishes all-OUT attack rules. Diagram includes threshold-to-reference edge. | Resolved at proposal level; implementation and transfer check remain required. |
| M2 | Opening states selected substantive full-text review, uneven depth, unreviewed details and four unavailable full texts. CSV preserves exact reading scope. | Resolved as disclosure; exhaustive reading itself is not claimed complete. |
| M3 | C1/C2/problem statement now use “not located in inspected sections”; closest-prior-art table gives bounded checked scopes and occupied components. | Resolved as wording and evidence structure; novelty remains provisional. |
| M4 | RQ4 freezes record/group identities independently of target outputs, using public/disjoint or OUT-reference difficulty. Target-derived groups are secondary. | Resolved at design level. |
| M5 | Stage E distinguishes conditional/marginal uncertainty, crossed record/target dependence, repeated reference/calibration pools and explicit conditional limitations. | Resolved at proposal level; exact resampling implementation and sufficient cluster counts still need pilot validation. |

Minor points are also addressed: separate global/equal-group-FPR contrasts; unique trained-instance cost accounting; disjoint-pilot freezing; development-only attack orientation; version-specific author caveats. Supplemental batch3 extraction now fills the previously missing numerical/model/future-work cells, without asserting all pages were read. The new P036 auxiliary-membership and P132 estimated-speedup caveats are present in the revised roadmap.

[DA-DECISION: Score 5/5 | ACTION: Concede M1–M5 after targeted verification | REASON: The revised proposal addresses each stated objection and preserves the remaining implementation, scope and novelty uncertainty.]

**Updated disposition:** suitable as a bounded evidence-informed research plan, with no remaining blocking objection from this targeted review. This is not scientific novelty certification, comprehensive corpus verification or evidence that proposed experimental effects will occur. Missing primary texts, empirical feasibility/power measurement and a frozen executable protocol remain prerequisites to the corresponding claims.

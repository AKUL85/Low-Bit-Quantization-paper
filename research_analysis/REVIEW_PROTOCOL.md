# Corpus audit protocol and provenance

Date: 2026-12-10. User-authorized scope: analyze all downloaded papers and the supplied Graphify graph; test prior gap claims; propose 3–5 contributions and a roadmap. This is a bounded corpus evidence audit with targeted external novelty checks, not a registered systematic review or a PRISMA-complete database search. The existing notes' topic and user-requested deliverables supply scope; no new formal review form is assumed.

## Source handling

160 indexed paper records, 156 local paper PDFs, one separate source-audit PDF and one separate planning Markdown document. Extracted 3,268 paper PDF pages with Poppler pdftotext -layout. Stable keys P001–P160 follow original metadata order. Originals are never edited. Manifest retains original paths and new SHA256 hashes. Extraction is not equivalent to reading; per-paper read_scope and evidence_locators identify inspected full-text sections. Supporting proofs and every appendix are not independently verified. The two source documents guide question discovery but are not primary scientific evidence.

Three bibliography/verification workers inspect disjoint batches, with root cross-checking closest competitors and graph. This is role-separated AI assistance, not independent human double screening. All indexed papers are retained, including adjacent topics, negative findings and inaccessible records. No abstract-only finding can support a core novelty assertion.

Fields: problem; methodology; models; datasets; benchmarks; reported results; author limitations; reader-inferred limitations; future work; evidence locators; bibliographic and access notes. A missing field must remain missing, not be inferred from similar papers. Page references use one-based PDF pages, which may differ from printed page numbers. Numeric results are source-reported, not reproduced.

## Research questions and design boundaries

Question: What membership-risk changes can be attributed to low-bit weight PTQ, conditional on attack adaptation, access, utility and group composition? Main domain: supervised classifiers. Distinguish training-set membership from calibration-set membership; black-box scores from released weights; single checkpoint from multiple releases; QAT from PTQ; WbA32 from WbAb. Extraction, inversion, secure inference, federated communication privacy and formal DP are distinct outcomes.

Interpretations and candidate hypotheses are labeled separately from verified source observations. Absence is bounded to inspected source sections and this search, never 'nobody has studied it'. An observed failure to attack is a lower bound on detectable vulnerability, not a privacy guarantee.

## Graph

Preserve Graphify's supplied community assignments. Separate citation, source-mention and keyword-overlap edges. Compute a citation-only undirected simple projection for betweenness and components, without keyword weights. Inspect actual sources behind promising cross-cluster connections. No missing edge establishes novelty; no citation establishes agreement. graph_statistics.json and tables/graph_*.csv record methods and results.

## External checks

Targeted web checks on closest competitors, publication metadata, missing texts and specific novelty hypotheses. Semantic Scholar API probe returned HTTP429; [S2-API-UNAVAILABLE]. Do not claim a complete S2 or DOI-resolution audit. Publisher/primary pages checked where available. Local full texts remain primary for detailed extractions. Sources discovered only on third-party mirrors are unresolved leads and excluded from substantive findings until primary text is accessible. Search log is in tables/external_checks.csv.

## Critical checkpoints

1. Scope: reject the presupposed INT3 privacy knee; fix threat-model and outcome distinctions; make budget modular (user says budget not fixed). PASS after these scope corrections.
2. Evidence: reconcile studies on their actual W/A precision, access and metric settings. Reject original plan's 'no INT3 study', 'CompLeak accuracy-only', and global accuracy-loss explanation. Keep calibration novelty unresolved. PASS only with those corrections recorded in the report.
3. Final: verify full record coverage, row fields, citations and graph totals; check proposed protocols for leakage, low-FPR support, utility confounding and novel-claim overreach. Record final review separately.

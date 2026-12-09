# Evidence and comparison files

Start with [the research report](../RESEARCH_GAP_AND_PROPOSAL.md).

| File | Purpose |
| --- | --- |
| [paper_comparison.csv](tables/paper_comparison.csv) | All 160 indexed records; actual full-text extraction fields, missingness and page locators |
| [closest_prior_art_comparison.csv](tables/closest_prior_art_comparison.csv) | Feature-by-feature comparison of the closest studies, with checked reading scopes |
| [research_gaps.csv](tables/research_gaps.csv) | Gaps, competing prior art, uncertainty and proposed validation |
| [proposed_contributions.csv](tables/proposed_contributions.csv) | Four candidate contributions and their conditional novelty |
| [recommended_benchmarks.csv](tables/recommended_benchmarks.csv) | Dataset, architecture, quantizer, attack, defense and metric choices |
| [experimental_roadmap.csv](tables/experimental_roadmap.csv) | Stages, deliverables and decision gates |
| [dataset_overlap.csv](tables/dataset_overlap.csv) | Shared dataset families across extracted records |
| [dataset_usage_evidence.csv](tables/dataset_usage_evidence.csv) | Exact dataset field and paper locator behind each family match |
| [graph_clusters.csv](tables/graph_clusters.csv) | Original Graphify communities with paper-only counts |
| [graph_bridge_papers.csv](tables/graph_bridge_papers.csv) | Citation-only projection centrality; not research-quality rankings |
| [graph_cross_cluster_citations.csv](tables/graph_cross_cluster_citations.csv) | Directed citations between original communities |
| [graph_core_relationships.csv](tables/graph_core_relationships.csv) | Preserved edge provenance among central papers |
| [prior_plan_corrections.csv](tables/prior_plan_corrections.csv) | Original proposal claims corrected by primary sources |
| [external_checks.csv](tables/external_checks.csv) | Primary metadata checks, access failures and external novelty leads |
| [search_log.csv](tables/search_log.csv) | Exact targeted web queries; not a database-complete search |

P001–P160 follow the original metadata order. All source PDFs remain unchanged. The manifest records PDF hashes and extraction paths. Local availability is 156/160; unavailable records remain in the comparison matrix. Bibliographic fields inherited from metadata are identified as such; confirmed corrections are documented in verification notes.

`read_scope` and `evidence_locators` describe sections/pages actually inspected. Extracting 3,268 pages does not mean every proof or appendix was verified. A source-reported result is not an independently reproduced result. `limitations_author` contains located author statements or bounded non-observations; `limitations_inferred` contains reviewer interpretations, not author admissions. Missing DOI cells mean no DOI was available in the indexed record.

`dataset_overlap.csv` is derived from extracted dataset fields. It is a family-level retrieval table: training, calibration and evaluation roles, variants, splits and preprocessing must be checked in `dataset_usage_evidence.csv` before numerical comparison. It does not count every mention of a dataset in PDF reference lists. Survey descriptions can be included, so its counts are not counts of independent original experiments.

Reproducibility: `extract_corpus.py` extracts local PDFs; `analyze_graph.py` computes graph tables; `build_report.py` builds the written report and decision tables; `merge_and_validate.py` merges completed extraction batches, builds dataset-overlap tables and validates coverage/hash integrity. `validation_summary.json` records the final structural checks. Re-running scripts only writes derived files in this analysis directory and the report, not source PDFs or metadata.

No experimental training, privacy attack execution or dataset download was performed. The roadmap's compute budget remains unset, per the user's instruction.

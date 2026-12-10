# Workspace audit

Audit date 10 December 2026. Workspace `/home/akul/Downloads/Notes`. The inspection covered 655 pre-existing project files, including hidden research caches. Git internals were counted for disk use. The repository was clean before report creation at commit `8987ebc`. The full 443-line proposal was read, including its evidence definitions, gap decisions, experimental roadmap and references. No existing project script was run.

## Research documents and key artifacts

| Location | Contents and role |
| --- | --- |
| [RESEARCH_GAP_AND_PROPOSAL.md](../RESEARCH_GAP_AND_PROPOSAL.md) | Current research gap, literature synthesis and experimental proposal. §4 records novelty decisions, §7 states research questions and §8 defines staged design. |
| [Low-Bit Weight Quantization and Membership Privacy_ Review, Gap Analysis, and Paper Plan.md](<../Low-Bit Weight Quantization and Membership Privacy_ Review, Gap Analysis, and Paper Plan.md>) | Initial thematic literature review, approximate PRISMA-style search, extraction table, earlier hypotheses and draft paper outline. Use the correction ledger when carrying claims forward. |
| [Quantization Membership Inference Privacy Audit.pdf](<../Quantization Membership Inference Privacy Audit.pdf>) | Separate 55-page background research document. Its text is [source_audit.txt](../research_analysis/fulltext/source_audit.txt). The metadata distinguishes its synthetic exercise and planned compute from paper evidence. |
| [README.md](../README.md) | Brief repository entry point. |
| [metadata/papers.json](../metadata/papers.json), [metadata/papers.csv](../metadata/papers.csv), [corpus_manifest.json](../research_analysis/corpus_manifest.json) | 160 bibliographic records. The manifest adds stable P001–P160 keys, local PDF and text paths, page counts, and SHA-256 digests. |
| [paper_comparison.csv](../research_analysis/tables/paper_comparison.csv) | 160 extracted evidence records with reading scopes, page locators, reported results and unresolved fields. |
| [closest_prior_art_comparison.csv](../research_analysis/tables/closest_prior_art_comparison.csv) | Seven feature-by-feature comparisons, including P032, P063, P093, P121, P124, P127 and P153. |
| [research_gaps.csv](../research_analysis/tables/research_gaps.csv), [proposed_contributions.csv](../research_analysis/tables/proposed_contributions.csv) | Six bounded gap decisions and four candidate contributions. |
| [prior_plan_corrections.csv](../research_analysis/tables/prior_plan_corrections.csv) | 11 corrections to the earlier plan. Includes established 3-bit and paired low-FPR prior art, broad accuracy-loss claims, two citation corrections and unresolved calibration overlap. |
| [dataset_overlap.csv](../research_analysis/tables/dataset_overlap.csv), [dataset_usage_evidence.csv](../research_analysis/tables/dataset_usage_evidence.csv) | 25 dataset families and 305 family-to-paper evidence rows. Shared names help retrieve protocols. Compare exact variants, splits, roles, preprocessing and model recipes before comparing results. |
| [graph.html](../graphify-out/graph.html), [graph.json](../graphify-out/graph.json), [GRAPH_REPORT.md](../graphify-out/GRAPH_REPORT.md) | Interactive Graphify view, serialized graph and summary. Verified 162 nodes and 2,503 links (1,101 citations, 1,266 keyword-overlap links and 136 source mentions). |
| [graph_statistics.json](../research_analysis/graph_statistics.json), [graph_clusters.csv](../research_analysis/tables/graph_clusters.csv), [graph_bridge_papers.csv](../research_analysis/tables/graph_bridge_papers.csv), [graph_cross_cluster_citations.csv](../research_analysis/tables/graph_cross_cluster_citations.csv), [graph_core_relationships.csv](../research_analysis/tables/graph_core_relationships.csv) | Derived graph statistics, paper-only cluster counts, citation centrality, inter-cluster links and edge evidence. No novelty inference follows from a missing edge. |
| [research_analysis/README.md](../research_analysis/README.md), [REVIEW_PROTOCOL.md](../research_analysis/REVIEW_PROTOCOL.md), [FINAL_CRITICAL_REVIEW.md](../research_analysis/FINAL_CRITICAL_REVIEW.md), [REVIEW_RESOLUTION.md](../research_analysis/REVIEW_RESOLUTION.md), [validation_summary.json](../research_analysis/validation_summary.json) | Prior corpus workflow, critique, revisions and structural validation. |
| [recommended_benchmarks.csv](../research_analysis/tables/recommended_benchmarks.csv), [experimental_roadmap.csv](../research_analysis/tables/experimental_roadmap.csv) | Candidate settings and seven-stage roadmap. These are planning artifacts. |
| [external_checks.csv](../research_analysis/tables/external_checks.csv), [search_log.csv](../research_analysis/tables/search_log.csv) | Historical primary-source checks and targeted search queries with their scope and access limits. |

## Remaining inventory by directory

| Location | Actual files |
| --- | --- |
| Root | The four documents above and `fetch_and_index_papers.py`. |
| `metadata/` | Alongside the two paper indexes: `download_issues.json`, `graph_edges.csv`, `graph_edges.json`, `research_notes.md`, `run_summary.json`, `search_log.json`, `search_plan.json`, `source_documents.json`, `source_references.json`. `metadata/.cache/` contains 275 cache entries and one lock file. |
| `papers/` | 156 paper PDFs, all mapped below. |
| `research_analysis/fulltext/` | 156 page-delimited paper extracts named by key and `source_audit.txt`. |
| `research_analysis/batches/` | `batch1.json` through `batch3.json` and `findings1.md` through `findings3.md`, plus nine scripts listed below. |
| `research_analysis/tables/` | Fifteen CSVs linked above and `papers_batch1.csv` (54 rows), `papers_batch2.csv` (53 rows), `papers_batch3.csv` (53 rows). With the two metadata CSVs, the workspace had 20 CSVs. |
| `graphify-out/` | Three graph files linked above and `cache/last_query_stamp`. |

**Python inventory (16 files).** `fetch_and_index_papers.py` collects and indexes literature. `research_analysis/` contains `extract_corpus.py`, `analyze_graph.py`, `merge_and_validate.py`, `compare_prior_art.py`, `build_report.py` and `tighten_report.py`. Under `research_analysis/batches/` are `build_batch1.py`, `refine_batch1.py`, `setup_batch2.py`, `read_batch2.py`, `evidence_batch2.py`, `readability_batch2.py`, `last_pass_batch2.py`, `finalize_batch2.py` and `write_batch2.py`. These are literature and reporting utilities. Both report-building scripts contain writes to the existing proposal.

**Experimental assets.** The workspace contained no raw benchmark dataset files or archives, notebooks, model checkpoints, attack score arrays, experimental run logs, model-training harness, or project environment lockfile. The CSVs describe literature, protocols and graph relationships. The Graphify HTML is the standalone graph visualization. The earlier Markdown and PDF may contain figures or prior illustrative calculations.

**Independent structural checks.** All 156 local PDF paths and all 156 paper text paths matched the manifest. SHA-256 matched for every PDF. Poppler `pdfinfo` returned 3,268 paper pages with no per-file differences. The 160 metadata IDs matched the manifest order and the four locally absent keys were P060, P068, P110 and P113. These checks verify the inventory and provenance. Findings cited from papers retain their source-reported status.

**Dataset attribution to resolve when locking the literature baseline.** Proposal §6 lists P092 beside Adult. P092 §5 and its extraction row list CelebA, UTKFace and FairFace task variants. The Adult overlap row includes P032 and omits P092. Use P032 as the verified Adult anchor. P032's Texas-50K predicts high hospital charges and must be distinguished from Texas-100. CIFAR-10 (60 records) and CIFAR-100 (48) are the two largest overlap families. Their counts include differing roles and survey coverage. [P092 full text](../research_analysis/fulltext/P092.txt) · [Dataset evidence](../research_analysis/tables/dataset_usage_evidence.csv)

## Paper file index

The local PDF filenames are version identifiers. Cite corrected bibliographic metadata and an explicit version where it matters. The manifest and comparison table provide titles, author lists and evidence locators for each key.

| Key | Local PDF | Text extraction |
| --- | --- | --- |
| P001 | [1998_quantization-696f46c1.pdf](../papers/1998_quantization-696f46c1.pdf) | [P001.txt](../research_analysis/fulltext/P001.txt) |
| P002 | [2009_0901.1365.pdf](../papers/2009_0901.1365.pdf) | [P002.txt](../research_analysis/fulltext/P002.txt) |
| P003 | [2015_1510.00149.pdf](../papers/2015_1510.00149.pdf) | [P003.txt](../research_analysis/fulltext/P003.txt) |
| P004 | [2016_1607.00133.pdf](../papers/2016_1607.00133.pdf) | [P004.txt](../research_analysis/fulltext/P004.txt) |
| P005 | [2016_1606.06160.pdf](../papers/2016_1606.06160.pdf) | [P005.txt](../research_analysis/fulltext/P005.txt) |
| P006 | [2017_1610.05820.pdf](../papers/2017_1610.05820.pdf) | [P006.txt](../research_analysis/fulltext/P006.txt) |
| P007 | [2018_1805.06085.pdf](../papers/2018_1805.06085.pdf) | [P007.txt](../research_analysis/fulltext/P007.txt) |
| P008 | [2018_1709.01604.pdf](../papers/2018_1709.01604.pdf) | [P008.txt](../research_analysis/fulltext/P008.txt) |
| P009 | [2018_1712.05877.pdf](../papers/2018_1712.05877.pdf) | [P009.txt](../research_analysis/fulltext/P009.txt) |
| P010 | [2018_1802.04889.pdf](../papers/2018_1802.04889.pdf) | [P010.txt](../research_analysis/fulltext/P010.txt) |
| P011 | [2019_1812.00910.pdf](../papers/2019_1812.00910.pdf) | [P011.txt](../research_analysis/fulltext/P011.txt) |
| P012 | [2019_1905.12101.pdf](../papers/2019_1905.12101.pdf) | [P012.txt](../research_analysis/fulltext/P012.txt) |
| P013 | [2019_1902.08874.pdf](../papers/2019_1902.08874.pdf) | [P013.txt](../research_analysis/fulltext/P013.txt) |
| P014 | [2019_1806.01246.pdf](../papers/2019_1806.01246.pdf) | [P014.txt](../research_analysis/fulltext/P014.txt) |
| P015 | [2019_1905.10291.pdf](../papers/2019_1905.10291.pdf) | [P015.txt](../research_analysis/fulltext/P015.txt) |
| P016 | [2019_1911.05248.pdf](../papers/2019_1911.05248.pdf) | [P016.txt](../research_analysis/fulltext/P016.txt) |
| P017 | [2019_1908.11229.pdf](../papers/2019_1908.11229.pdf) | [P017.txt](../research_analysis/fulltext/P017.txt) |
| P018 | [2020_2006.07709.pdf](../papers/2020_2006.07709.pdf) | [P018.txt](../research_analysis/fulltext/P018.txt) |
| P019 | [2020_2010.03058.pdf](../papers/2020_2010.03058.pdf) | [P019.txt](../research_analysis/fulltext/P019.txt) |
| P020 | [2020_1911.11607.pdf](../papers/2020_1911.11607.pdf) | [P020.txt](../research_analysis/fulltext/P020.txt) |
| P021 | [2020_1906.05271.pdf](../papers/2020_1906.05271.pdf) | [P021.txt](../research_analysis/fulltext/P021.txt) |
| P022 | [2020_2012.07805.pdf](../papers/2020_2012.07805.pdf) | [P022.txt](../research_analysis/fulltext/P022.txt) |
| P023 | [2020_1902.08153.pdf](../papers/2020_1902.08153.pdf) | [P023.txt](../research_analysis/fulltext/P023.txt) |
| P024 | [2020_2003.10595.pdf](../papers/2020_2003.10595.pdf) | [P024.txt](../research_analysis/fulltext/P024.txt) |
| P025 | [2020_the-discrete-gaussian-for-differential-privacy-8f362c5d.pdf](../papers/2020_the-discrete-gaussian-for-differential-privacy-8f362c5d.pdf) | [P025.txt](../research_analysis/fulltext/P025.txt) |
| P026 | [2020_2004.10568.pdf](../papers/2020_2004.10568.pdf) | [P026.txt](../research_analysis/fulltext/P026.txt) |
| P027 | [2020_2008.03703.pdf](../papers/2020_2008.03703.pdf) | [P027.txt](../research_analysis/fulltext/P027.txt) |
| P028 | [2021_2106.08295.pdf](../papers/2021_2106.08295.pdf) | [P028.txt](../research_analysis/fulltext/P028.txt) |
| P029 | [2021_2008.13578.pdf](../papers/2021_2008.13578.pdf) | [P029.txt](../research_analysis/fulltext/P029.txt) |
| P030 | [2021_2102.05426.pdf](../papers/2021_2102.05426.pdf) | [P030.txt](../research_analysis/fulltext/P030.txt) |
| P031 | [2021_defense-against-membership-inference-attack-applying-domain-adaptation-with-addictive-nois-d1e01fd4.pdf](../papers/2021_defense-against-membership-inference-attack-applying-domain-adaptation-with-addictive-nois-d1e01fd4.pdf) | [P031.txt](../research_analysis/fulltext/P031.txt) |
| P032 | [2021_1906.00389.pdf](../papers/2021_1906.00389.pdf) | [P032.txt](../research_analysis/fulltext/P032.txt) |
| P033 | [2020_2007.14321.pdf](../papers/2020_2007.14321.pdf) | [P033.txt](../research_analysis/fulltext/P033.txt) |
| P034 | [2021_2110.05679.pdf](../papers/2021_2110.05679.pdf) | [P034.txt](../research_analysis/fulltext/P034.txt) |
| P035 | [2021_2002.12062.pdf](../papers/2021_2002.12062.pdf) | [P035.txt](../research_analysis/fulltext/P035.txt) |
| P036 | [2021_1906.06589.pdf](../papers/2021_1906.06589.pdf) | [P036.txt](../research_analysis/fulltext/P036.txt) |
| P037 | [2021_2110.08324.pdf](../papers/2021_2110.08324.pdf) | [P037.txt](../research_analysis/fulltext/P037.txt) |
| P038 | [2021_2005.13702.pdf](../papers/2021_2005.13702.pdf) | [P038.txt](../research_analysis/fulltext/P038.txt) |
| P039 | [2021_2011.03731.pdf](../papers/2021_2011.03731.pdf) | [P039.txt](../research_analysis/fulltext/P039.txt) |
| P040 | [2021_2109.12298.pdf](../papers/2021_2109.12298.pdf) | [P040.txt](../research_analysis/fulltext/P040.txt) |
| P041 | [2021_2102.06387.pdf](../papers/2021_2102.06387.pdf) | [P041.txt](../research_analysis/fulltext/P041.txt) |
| P042 | [2021_2110.04995.pdf](../papers/2021_2110.04995.pdf) | [P042.txt](../research_analysis/fulltext/P042.txt) |
| P043 | [2022_2103.13630.pdf](../papers/2022_2103.13630.pdf) | [P043.txt](../research_analysis/fulltext/P043.txt) |
| P044 | [2022_2111.09679.pdf](../papers/2022_2111.09679.pdf) | [P044.txt](../research_analysis/fulltext/P044.txt) |
| P045 | [2022_investigating-and-mitigating-effects-of-quantization-on-algorithmic-bias-0ea61d29.pdf](../papers/2022_investigating-and-mitigating-effects-of-quantization-on-algorithmic-bias-0ea61d29.pdf) | [P045.txt](../research_analysis/fulltext/P045.txt) |
| P046 | [2022_2203.09566.pdf](../papers/2022_2203.09566.pdf) | [P046.txt](../research_analysis/fulltext/P046.txt) |
| P047 | [2022_2202.03335.pdf](../papers/2022_2202.03335.pdf) | [P047.txt](../research_analysis/fulltext/P047.txt) |
| P048 | [2022_2208.14933.pdf](../papers/2022_2208.14933.pdf) | [P048.txt](../research_analysis/fulltext/P048.txt) |
| P049 | [2022_2112.03570.pdf](../papers/2022_2112.03570.pdf) | [P049.txt](../research_analysis/fulltext/P049.txt) |
| P050 | [2022_2103.07853.pdf](../papers/2022_2103.07853.pdf) | [P050.txt](../research_analysis/fulltext/P050.txt) |
| P051 | [2022_2111.08440.pdf](../papers/2022_2111.08440.pdf) | [P051.txt](../research_analysis/fulltext/P051.txt) |
| P052 | [2022_2208.11580.pdf](../papers/2022_2208.11580.pdf) | [P052.txt](../research_analysis/fulltext/P052.txt) |
| P053 | [2022_2203.08134.pdf](../papers/2022_2203.08134.pdf) | [P053.txt](../research_analysis/fulltext/P053.txt) |
| P054 | [2022_2205.13574.pdf](../papers/2022_2205.13574.pdf) | [P054.txt](../research_analysis/fulltext/P054.txt) |
| P055 | [2022_2203.05740.pdf](../papers/2022_2203.05740.pdf) | [P055.txt](../research_analysis/fulltext/P055.txt) |
| P056 | [2022_2203.03929.pdf](../papers/2022_2203.03929.pdf) | [P056.txt](../research_analysis/fulltext/P056.txt) |
| P057 | [2022_2205.10683.pdf](../papers/2022_2205.10683.pdf) | [P057.txt](../research_analysis/fulltext/P057.txt) |
| P058 | [2022_2212.08349.pdf](../papers/2022_2212.08349.pdf) | [P058.txt](../research_analysis/fulltext/P058.txt) |
| P059 | [2022_2206.10469.pdf](../papers/2022_2206.10469.pdf) | [P059.txt](../research_analysis/fulltext/P059.txt) |
| P060 | Absent locally | Absent locally |
| P061 | [2020_2010.00912.pdf](../papers/2020_2010.00912.pdf) | [P061.txt](../research_analysis/fulltext/P061.txt) |
| P062 | [2022_2204.13650.pdf](../papers/2022_2204.13650.pdf) | [P062.txt](../research_analysis/fulltext/P062.txt) |
| P063 | [2023_deep-neural-network-quantization-framework-for-effective-defense-against-membership-infere-0dd06fea.pdf](../papers/2023_deep-neural-network-quantization-framework-for-effective-defense-against-membership-infere-0dd06fea.pdf) | [P063.txt](../research_analysis/fulltext/P063.txt) |
| P064 | [2023_2310.16789.pdf](../papers/2023_2310.16789.pdf) | [P064.txt](../research_analysis/fulltext/P064.txt) |
| P065 | [2023_2306.06076.pdf](../papers/2023_2306.06076.pdf) | [P065.txt](../research_analysis/fulltext/P065.txt) |
| P066 | [2023_2312.02400.pdf](../papers/2023_2312.02400.pdf) | [P066.txt](../research_analysis/fulltext/P066.txt) |
| P067 | [2023_2308.09723.pdf](../papers/2023_2308.09723.pdf) | [P067.txt](../research_analysis/fulltext/P067.txt) |
| P068 | Absent locally | Absent locally |
| P069 | [2023_2310.14369.pdf](../papers/2023_2310.14369.pdf) | [P069.txt](../research_analysis/fulltext/P069.txt) |
| P070 | [2022_2210.17323.pdf](../papers/2022_2210.17323.pdf) | [P070.txt](../research_analysis/fulltext/P070.txt) |
| P071 | [2023_2306.11754.pdf](../papers/2023_2306.11754.pdf) | [P071.txt](../research_analysis/fulltext/P071.txt) |
| P072 | [2023_2305.08846.pdf](../papers/2023_2305.08846.pdf) | [P072.txt](../research_analysis/fulltext/P072.txt) |
| P073 | [2023_2305.14314.pdf](../papers/2023_2305.14314.pdf) | [P073.txt](../research_analysis/fulltext/P073.txt) |
| P074 | [2023_2306.11913.pdf](../papers/2023_2306.11913.pdf) | [P074.txt](../research_analysis/fulltext/P074.txt) |
| P075 | [2023_2307.03694.pdf](../papers/2023_2307.03694.pdf) | [P075.txt](../research_analysis/fulltext/P075.txt) |
| P076 | [2023_2303.03446.pdf](../papers/2023_2303.03446.pdf) | [P076.txt](../research_analysis/fulltext/P076.txt) |
| P077 | [2023_2302.07956.pdf](../papers/2023_2302.07956.pdf) | [P077.txt](../research_analysis/fulltext/P077.txt) |
| P078 | [2023_2312.05662.pdf](../papers/2023_2312.05662.pdf) | [P078.txt](../research_analysis/fulltext/P078.txt) |
| P079 | [2024_ae-qdrop-towards-accurate-and-efficient-low-bit-post-training-quantization-for-a-convoluti-ca6acb13.pdf](../papers/2024_ae-qdrop-towards-accurate-and-efficient-low-bit-post-training-quantization-for-a-convoluti-ca6acb13.pdf) | [P079.txt](../research_analysis/fulltext/P079.txt) |
| P080 | [2023_2306.00978.pdf](../papers/2023_2306.00978.pdf) | [P080.txt](../research_analysis/fulltext/P080.txt) |
| P081 | [2024_2406.13474.pdf](../papers/2024_2406.13474.pdf) | [P081.txt](../research_analysis/fulltext/P081.txt) |
| P082 | [2023_2309.06982.pdf](../papers/2023_2309.06982.pdf) | [P082.txt](../research_analysis/fulltext/P082.txt) |
| P083 | [2024_2310.20682.pdf](../papers/2024_2310.20682.pdf) | [P083.txt](../research_analysis/fulltext/P083.txt) |
| P084 | [2024_2410.12187.pdf](../papers/2024_2410.12187.pdf) | [P084.txt](../research_analysis/fulltext/P084.txt) |
| P085 | [2024_2402.07841.pdf](../papers/2024_2402.07841.pdf) | [P085.txt](../research_analysis/fulltext/P085.txt) |
| P086 | [2023_2312.03262.pdf](../papers/2023_2312.03262.pdf) | [P086.txt](../research_analysis/fulltext/P086.txt) |
| P087 | [2023_2307.01610.pdf](../papers/2023_2307.01610.pdf) | [P087.txt](../research_analysis/fulltext/P087.txt) |
| P088 | [2024_2405.07135.pdf](../papers/2024_2405.07135.pdf) | [P088.txt](../research_analysis/fulltext/P088.txt) |
| P089 | [2023_2312.05761.pdf](../papers/2023_2312.05761.pdf) | [P089.txt](../research_analysis/fulltext/P089.txt) |
| P090 | [2024_2402.06606.pdf](../papers/2024_2402.06606.pdf) | [P090.txt](../research_analysis/fulltext/P090.txt) |
| P091 | [2024_2405.10096.pdf](../papers/2024_2405.10096.pdf) | [P091.txt](../research_analysis/fulltext/P091.txt) |
| P092 | [2024_when-fairness-meets-privacy-exploring-privacy-threats-in-fair-binary-classifiers-via-membe-cb936ab1.pdf](../papers/2024_when-fairness-meets-privacy-exploring-privacy-threats-in-fair-binary-classifiers-via-membe-cb936ab1.pdf) | [P092.txt](../research_analysis/fulltext/P092.txt) |
| P093 | [2025_2512.15335.pdf](../papers/2025_2512.15335.pdf) | [P093.txt](../research_analysis/fulltext/P093.txt) |
| P094 | [2024_2406.16201.pdf](../papers/2024_2406.16201.pdf) | [P094.txt](../research_analysis/fulltext/P094.txt) |
| P095 | [2024_2410.16454.pdf](../papers/2024_2410.16454.pdf) | [P095.txt](../research_analysis/fulltext/P095.txt) |
| P096 | [2025_defending-against-membership-inference-attacks-on-iteratively-pruned-deep-neural-networks-cffdcc71.pdf](../papers/2025_defending-against-membership-inference-attacks-on-iteratively-pruned-deep-neural-networks-cffdcc71.pdf) | [P096.txt](../research_analysis/fulltext/P096.txt) |
| P097 | [2024_2403.03048.pdf](../papers/2024_2403.03048.pdf) | [P097.txt](../research_analysis/fulltext/P097.txt) |
| P098 | [2024_2403.18254.pdf](../papers/2024_2403.18254.pdf) | [P098.txt](../research_analysis/fulltext/P098.txt) |
| P099 | [2026_2604.23426.pdf](../papers/2026_2604.23426.pdf) | [P099.txt](../research_analysis/fulltext/P099.txt) |
| P100 | [2025_2510.19773.pdf](../papers/2025_2510.19773.pdf) | [P100.txt](../research_analysis/fulltext/P100.txt) |
| P101 | [2025_2509.07222.pdf](../papers/2025_2509.07222.pdf) | [P101.txt](../research_analysis/fulltext/P101.txt) |
| P102 | [2025_2505.18773.pdf](../papers/2025_2505.18773.pdf) | [P102.txt](../research_analysis/fulltext/P102.txt) |
| P103 | [2024_2405.07562.pdf](../papers/2024_2405.07562.pdf) | [P103.txt](../research_analysis/fulltext/P103.txt) |
| P104 | [2025_2508.00128.pdf](../papers/2025_2508.00128.pdf) | [P104.txt](../research_analysis/fulltext/P104.txt) |
| P105 | [2025_2402.06674.pdf](../papers/2025_2402.06674.pdf) | [P105.txt](../research_analysis/fulltext/P105.txt) |
| P106 | [2025_2508.07054.pdf](../papers/2025_2508.07054.pdf) | [P106.txt](../research_analysis/fulltext/P106.txt) |
| P107 | [2024_2406.03880.pdf](../papers/2024_2406.03880.pdf) | [P107.txt](../research_analysis/fulltext/P107.txt) |
| P108 | [2025_2404.02936.pdf](../papers/2025_2404.02936.pdf) | [P108.txt](../research_analysis/fulltext/P108.txt) |
| P109 | [2025_2502.18623.pdf](../papers/2025_2502.18623.pdf) | [P109.txt](../research_analysis/fulltext/P109.txt) |
| P110 | Absent locally | Absent locally |
| P111 | [2025_2508.01636.pdf](../papers/2025_2508.01636.pdf) | [P111.txt](../research_analysis/fulltext/P111.txt) |
| P112 | [2023_2311.13686.pdf](../papers/2023_2311.13686.pdf) | [P112.txt](../research_analysis/fulltext/P112.txt) |
| P113 | Absent locally | Absent locally |
| P114 | [2025_2504.09629.pdf](../papers/2025_2504.09629.pdf) | [P114.txt](../research_analysis/fulltext/P114.txt) |
| P115 | [2025_2505.13249.pdf](../papers/2025_2505.13249.pdf) | [P115.txt](../research_analysis/fulltext/P115.txt) |
| P116 | [2025_2503.13917.pdf](../papers/2025_2503.13917.pdf) | [P116.txt](../research_analysis/fulltext/P116.txt) |
| P117 | [2025_2406.17975.pdf](../papers/2025_2406.17975.pdf) | [P117.txt](../research_analysis/fulltext/P117.txt) |
| P118 | [2025_2411.03363.pdf](../papers/2025_2411.03363.pdf) | [P118.txt](../research_analysis/fulltext/P118.txt) |
| P119 | [2025_2510.06213.pdf](../papers/2025_2510.06213.pdf) | [P119.txt](../research_analysis/fulltext/P119.txt) |
| P120 | [2025_2504.07170.pdf](../papers/2025_2504.07170.pdf) | [P120.txt](../research_analysis/fulltext/P120.txt) |
| P121 | [2025_understanding-the-unfairness-in-network-quantization-0513792b.pdf](../papers/2025_understanding-the-unfairness-in-network-quantization-0513792b.pdf) | [P121.txt](../research_analysis/fulltext/P121.txt) |
| P122 | [2026_2603.22987.pdf](../papers/2026_2603.22987.pdf) | [P122.txt](../research_analysis/fulltext/P122.txt) |
| P123 | [2026_2610.40345.pdf](../papers/2026_2610.40345.pdf) | [P123.txt](../research_analysis/fulltext/P123.txt) |
| P124 | [2026_2502.06567.pdf](../papers/2026_2502.06567.pdf) | [P124.txt](../research_analysis/fulltext/P124.txt) |
| P125 | [2026_2611.38614.pdf](../papers/2026_2611.38614.pdf) | [P125.txt](../research_analysis/fulltext/P125.txt) |
| P126 | [2026_2607.25451.pdf](../papers/2026_2607.25451.pdf) | [P126.txt](../research_analysis/fulltext/P126.txt) |
| P127 | [2026_2507.16872.pdf](../papers/2026_2507.16872.pdf) | [P127.txt](../research_analysis/fulltext/P127.txt) |
| P128 | [2025_2508.02312.pdf](../papers/2025_2508.02312.pdf) | [P128.txt](../research_analysis/fulltext/P128.txt) |
| P129 | [2026_deep-neural-network-inference-on-an-integrated-reconfigurable-photonic-tensor-processor-32cafe3a.pdf](../papers/2026_deep-neural-network-inference-on-an-integrated-reconfigurable-photonic-tensor-processor-32cafe3a.pdf) | [P129.txt](../research_analysis/fulltext/P129.txt) |
| P130 | [2026_2605.27292.pdf](../papers/2026_2605.27292.pdf) | [P130.txt](../research_analysis/fulltext/P130.txt) |
| P131 | [2026_2602.11513.pdf](../papers/2026_2602.11513.pdf) | [P131.txt](../research_analysis/fulltext/P131.txt) |
| P132 | [2025_2509.03472.pdf](../papers/2025_2509.03472.pdf) | [P132.txt](../research_analysis/fulltext/P132.txt) |
| P133 | [2026_2605.02196.pdf](../papers/2026_2605.02196.pdf) | [P133.txt](../research_analysis/fulltext/P133.txt) |
| P134 | [2026_2602.02538.pdf](../papers/2026_2602.02538.pdf) | [P134.txt](../research_analysis/fulltext/P134.txt) |
| P135 | [2026_2610.07197.pdf](../papers/2026_2610.07197.pdf) | [P135.txt](../research_analysis/fulltext/P135.txt) |
| P136 | [2026_2602.00567.pdf](../papers/2026_2602.00567.pdf) | [P136.txt](../research_analysis/fulltext/P136.txt) |
| P137 | [2026_2605.15138.pdf](../papers/2026_2605.15138.pdf) | [P137.txt](../research_analysis/fulltext/P137.txt) |
| P138 | [2026_2609.34564.pdf](../papers/2026_2609.34564.pdf) | [P138.txt](../research_analysis/fulltext/P138.txt) |
| P139 | [2026_2609.33136.pdf](../papers/2026_2609.33136.pdf) | [P139.txt](../research_analysis/fulltext/P139.txt) |
| P140 | [2026_2605.29845.pdf](../papers/2026_2605.29845.pdf) | [P140.txt](../research_analysis/fulltext/P140.txt) |
| P141 | [2025_2511.14763.pdf](../papers/2025_2511.14763.pdf) | [P141.txt](../research_analysis/fulltext/P141.txt) |
| P142 | [2026_meta-learning-based-few-shot-membership-inference-attacks-under-restricted-black-box-acces-f2b82548.pdf](../papers/2026_meta-learning-based-few-shot-membership-inference-attacks-under-restricted-black-box-acces-f2b82548.pdf) | [P142.txt](../research_analysis/fulltext/P142.txt) |
| P143 | [2026_noise-resilient-photonic-neural-networks-through-adaptive-quantization-2de64041.pdf](../papers/2026_noise-resilient-photonic-neural-networks-through-adaptive-quantization-2de64041.pdf) | [P143.txt](../research_analysis/fulltext/P143.txt) |
| P144 | [2026_2609.25014.pdf](../papers/2026_2609.25014.pdf) | [P144.txt](../research_analysis/fulltext/P144.txt) |
| P145 | [2025_2505.11837.pdf](../papers/2025_2505.11837.pdf) | [P145.txt](../research_analysis/fulltext/P145.txt) |
| P146 | [2026_2510.20616.pdf](../papers/2026_2510.20616.pdf) | [P146.txt](../research_analysis/fulltext/P146.txt) |
| P147 | [2026_2610.00382.pdf](../papers/2026_2610.00382.pdf) | [P147.txt](../research_analysis/fulltext/P147.txt) |
| P148 | [2026_on-device-is-not-private-measuring-membership-leakage-in-lightweight-sensor-anomaly-detect-f0997ea2.pdf](../papers/2026_on-device-is-not-private-measuring-membership-leakage-in-lightweight-sensor-anomaly-detect-f0997ea2.pdf) | [P148.txt](../research_analysis/fulltext/P148.txt) |
| P149 | [2026_optifluence-principled-design-of-privacy-canaries-31754282.pdf](../papers/2026_optifluence-principled-design-of-privacy-canaries-31754282.pdf) | [P149.txt](../research_analysis/fulltext/P149.txt) |
| P150 | [2026_2601.15538.pdf](../papers/2026_2601.15538.pdf) | [P150.txt](../research_analysis/fulltext/P150.txt) |
| P151 | [2026_2602.13151.pdf](../papers/2026_2602.13151.pdf) | [P151.txt](../research_analysis/fulltext/P151.txt) |
| P152 | [2026_2609.27355.pdf](../papers/2026_2609.27355.pdf) | [P152.txt](../research_analysis/fulltext/P152.txt) |
| P153 | [2026_2610.37488.pdf](../papers/2026_2610.37488.pdf) | [P153.txt](../research_analysis/fulltext/P153.txt) |
| P154 | [2026_2603.07567.pdf](../papers/2026_2603.07567.pdf) | [P154.txt](../research_analysis/fulltext/P154.txt) |
| P155 | [2026_2603.25284.pdf](../papers/2026_2603.25284.pdf) | [P155.txt](../research_analysis/fulltext/P155.txt) |
| P156 | [2026_2601.15874.pdf](../papers/2026_2601.15874.pdf) | [P156.txt](../research_analysis/fulltext/P156.txt) |
| P157 | [2026_2602.07374.pdf](../papers/2026_2602.07374.pdf) | [P157.txt](../research_analysis/fulltext/P157.txt) |
| P158 | [2026_2608.22179.pdf](../papers/2026_2608.22179.pdf) | [P158.txt](../research_analysis/fulltext/P158.txt) |
| P159 | [2026_when-do-membership-inference-attacks-succeed-an-empirical-study-of-overfitting-in-fine-tun-76b57a9b.pdf](../papers/2026_when-do-membership-inference-attacks-succeed-an-empirical-study-of-overfitting-in-fine-tun-76b57a9b.pdf) | [P159.txt](../research_analysis/fulltext/P159.txt) |
| P160 | [2026_2609.11716.pdf](../papers/2026_2609.11716.pdf) | [P160.txt](../research_analysis/fulltext/P160.txt) |

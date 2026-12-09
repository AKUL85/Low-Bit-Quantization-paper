# Research notes and graph guide

The shared research question is whether changing the precision of a trained model's weights changes what an observer can infer about an individual training record, at comparable predictive utility. The inputs were a research plan and an audit blueprint. The initial directory contained those two files and no other Markdown, PDF, or BibTeX files.

The 8 December 2026 collection contains 160 indexed works and 156 local PDFs. Its graph has 1,101 paper citations, 136 document-to-paper mentions and 1,266 keyword-overlap edges. Of the 213 numbered source entries, 160 resolve to paper IDs, 52 are contextual or peripheral, and one is unresolved. Several entries point to the same paper. The [live run summary](run_summary.json) updates when the indexer runs again.

## What the documents contribute

| Source | Concepts and search vocabulary | What to keep distinct |
|---|---|---|
| Markdown plan, Parts B–D and “Must-Cite List” | Weight-only INT8, INT4, INT3, INT2 and ternary PTQ. RTN, AdaRound, BRECQ, OBC, QDrop, PACT, BSQ and HAWQ. Per-example memorization, calibration-set membership, rounding error and logit margins. | The INT3 transition, redistribution of subgroup membership risk, and comparisons with accuracy-matched DP-SGD or early stopping are proposed tests. The document labels its previous search counts approximate. |
| PDF audit, §§1–4 | Matched versus mismatched shadow precision, full-precision versus compressed releases, skewed membership priors, positive predictive value, low-FPR TPR and seed stability. It extends coverage to NF4, GGUF, AWQ, GPTQ, verbatim extraction and post-unlearning recovery. | The PDF discusses published measurements, its own Gaussian simulation, and a proposed vision/tabular/text experiment. Only the first category provides results from the cited studies. |
| Both | Black-box score queries, label-only access, white-box access to weights or gradients, single versus paired checkpoints. Online/offline LiRA, RMIA, loss/entropy methods and shadow classifiers. | Black-box and white-box access expose different signals. Accuracy, AUC and TPR at a specified FPR measure different outcomes. Training-set and calibration-set membership identify different populations. |

The plans span CIFAR and TinyImageNet image models, Purchase, Texas, Location or Adult tabular tasks, fine-tuned text classifiers, and generative language models. A useful graph filter is the privacy outcome. Membership inference asks whether a record participated in training. Extraction asks whether model output reproduces content. Unlearning durability asks whether forgotten information becomes recoverable after quantization. Subgroup predictive accuracy, confidentiality during private inference and privacy of federated updates are additional adjacent topics.

## Research anchors

| Question | Papers and provenance |
|---|---|
| What happens to membership inference after PTQ or QAT? | Zhang et al. examine AdaRound, BRECQ and OBC at several precisions. Fu et al. compare QAT and PTQ across vision and tabular settings. Their scopes differ on weight-only versus joint weight and activation quantization. [Bits for Privacy](https://doi.org/10.1109/Trustcom66490.2025.00099) · [Fu et al.](https://arxiv.org/abs/2610.37488) |
| How does the answer change when the observer sees several releases? | CompLeak studies access to original and compressed classifiers, including quantization, pruning and weight clustering. [Li et al., USENIX Security](https://www.usenix.org/conference/usenixsecurity26/presentation/li-na) |
| What can a theoretical security indicator say? | Aubinais et al. study per-sample losses and an asymptotic indicator for quantized models. The published title and venue resolve an inconsistency between the two inputs. [AISTATS 2026](https://proceedings.mlr.press/v300/aubinais26a.html) · [arXiv version](https://arxiv.org/abs/2502.06567) |
| Which auditing methods anchor comparisons? | Shokri et al. introduce a shadow-model baseline, Carlini et al. emphasize low false-positive rates with LiRA, and Zarifzadeh et al. develop RMIA for settings with fewer reference models. [Shokri et al.](https://doi.org/10.1109/SP.2017.41) · [LiRA](https://arxiv.org/abs/2112.03570) · [RMIA](https://proceedings.mlr.press/v235/zarifzadeh24a.html) |
| What do related outcomes add? | Liu et al. study quantization and subgroup accuracy. DPQuant combines quantization with private training. Zhang et al. evaluate low-bit conversion after LLM unlearning. These papers address different endpoints and supply useful comparison groups. [Subgroup accuracy](https://proceedings.mlr.press/v267/liu25au.html) · [DPQuant](https://proceedings.iclr.cc/paper_files/paper/2026/hash/fe74409636510531ef184369f029d99f-Abstract-Conference.html) · [Unlearning](https://arxiv.org/abs/2410.16454) |

Earlier works named in the documents include Kowalski, Famili and Lao on QAT, Famili and Lao on MIA-aware quantization, Jin, Lou and Gao on compressed classifiers, Hooker et al. on disparate compression effects, and Abadi et al. on DP-SGD. Paper records carry source-document mentions and numbered locators where available.

## Tracing citations in the supplied files

The [source ledger](source_references.json) retains all 62 numbered entries from the Markdown and all 151 from the PDF, including repeated URLs, rejected peripheral material, and incomplete references. Search by document ID and number. Each entry retains the original text, the parsed URL, the resolution and the matched paper ID, when available. The [source documents](source_documents.json) contain per-document topics, algorithms, threat models and proposed questions.

A source-mention edge records what a document names or lists. It does not certify that a numbered citation supports the adjacent sentence. For example, Markdown source 13 points to *Bits and Memories*, although one sentence uses 13 for Aubinais et al. The PDF's reference 18 literally says `unknown_url`. Its reference 127 links to a paper about decentralized model merging. Author-only mentions such as “Chen, Sun, and Zhao (Computing Journal 2023)” should be checked against a primary record before use in a manuscript.

## Importing the graph

1. Load [papers.json](papers.json) as paper nodes and [source_documents.json](source_documents.json) as two document nodes. Use the `id` field as the node key. An arXiv version and a verified publication can share a node, with alternate titles, DOIs and OpenAlex IDs retained.
2. Load [graph_edges.json](graph_edges.json). A directed `cites` edge runs **from citing paper to cited paper**. Reverse it in a query to find works cited by others. Evidence records the API relationship or an exact normalized title located after a bibliography heading in the downloaded PDF. A directed `source_mentions` edge runs from a local document to a paper, with source numbers or body matches.
3. Treat `keyword_overlap` as undirected. Its evidence lists the keywords shared by the two title/abstract records. The weight is the number of shared terms divided by the number of distinct terms across the two records (Jaccard similarity). The default requires two shared terms and a weight of at least 0.30. This relation measures vocabulary overlap and can be filtered independently of citations.

The CSV tables have the same rows and fields as their JSON counterparts. Array and object cells contain JSON. Local PDF paths are relative to the project root. The `references` and `citations` lists describe the indexed corpus. `references_openalex` and `references_doi` retain additional external identifiers. For selected seed papers, `citing_works_sample` stores the first page of incoming records returned by Semantic Scholar. Global OpenAlex citation counts are per publication record and should not be added across versions.

## Reproducing or expanding the search

Run from the project root with Python 3, the Python `requests` package, and Poppler's `pdftotext` and `pdfinfo` on PATH.

```bash
python3 fetch_and_index_papers.py
python3 fetch_and_index_papers.py --query 'ti:"membership inference" AND abs:"weight-only"' --limit 20
```

Edit [search_plan.json](search_plan.json) for persistent queries, title/identifier seeds, version links or keyword patterns. Use `--refresh` to request fresh API results, or `--metadata-only` to rebuild tables without new transfers. The library is additive across runs. Existing PDFs are checked with Poppler and their recorded SHA-256 digest. The [search log](search_log.json) records query bounds, returned identifiers, selected works and API failures. The [download log](download_issues.json) distinguishes missing OA links from failed transfers. The [run summary](run_summary.json) gives counts for the latest run.

This is a rank-limited, AI-assisted collection for graph exploration. Counts describe this local corpus. Index coverage, anonymous API quotas, PDF text extraction and title changes can leave citation edges missing. Source-document gap claims remain hypotheses. The `abstract_type` field identifies the QL-PGD record's paraphrase of the publisher abstract.

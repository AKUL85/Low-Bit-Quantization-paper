# Low-bit quantization and membership privacy

[Open the interactive graph](graph.html) or [download the graph data](graph.json). The graph contains 160 papers and two source documents. 156 papers have a local PDF. Select a work to open its PDF or publication record.

## Relationships

| Relationship | Count | How to read it |
|---|---:|---|
| Citations | 1,101 | Arrows run from a citing paper to the work it cites. Each edge carries its original evidence. |
| Source mentions | 136 | Arrows run from the supplied plan or audit to a paper named in its body or bibliography. |
| Keyword overlap | 1,266 | Undirected. Weight is the Jaccard similarity of the indexed keywords. Enable the checkbox to see these edges. |

## Communities

Graphify clustered an undirected projection of the indexed relationships with the Louvain algorithm. Parallel relationships contributed their summed weights. The subject labels summarize the papers in each group.

| Community | Nodes | Most cited within this corpus |
|---|---:|---|
| Disparate privacy risks and memorization | 18 | [Auditing Differentially Private Machine Learning: How Private is Private SGD?](../papers/2020_2006.07709.pdf) (14) |
| Membership detection in language models | 17 | [Extracting Training Data from Large Language Models](../papers/2020_2012.07805.pdf) (39) |
| Reference models and low-FPR auditing | 15 | [Membership Inference Attacks From First Principles](../papers/2022_2112.03570.pdf) (47) |
| Private quantization in distributed learning | 15 | [The Distributed Discrete Gaussian Mechanism for Federated Learning with Secure Aggregation](../papers/2021_2102.06387.pdf) (5) |
| Low-bit quantization for vision | 14 | [Up or Down? Adaptive Rounding for Post-Training Quantization](../papers/2020_2004.10568.pdf) (21) |
| Compression, fairness and model utility | 14 | [A Survey of Quantization Methods for Efficient Neural Network Inference](../papers/2022_2103.13630.pdf) (19) |
| Quantized language models and unlearning | 13 | [QLoRA: Efficient Finetuning of Quantized LLMs](../papers/2023_2305.14314.pdf) (11) |
| Differentially private training | 12 | [Deep Learning with Differential Privacy](../papers/2016_1607.00133.pdf) (68) |
| Pruning, generalization and privacy leakage | 12 | [Privacy Risk in Machine Learning: Analyzing the Connection to Overfitting](../papers/2018_1709.01604.pdf) (67) |
| Weight-only quantization for LLMs | 12 | [OPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers](../papers/2022_2210.17323.pdf) (17) |
| Membership inference under varied access | 11 | [Membership Inference Attacks Against Machine Learning Models](../papers/2017_1610.05820.pdf) (83) |
| Membership defenses and knowledge transfer | 8 | [Label-Only Membership Inference Attacks](../papers/2020_2007.14321.pdf) (24) |
| Differential privacy with compression | 1 | [Differential privacy with compression](../papers/2009_0901.1365.pdf) (0) |

## Scope

This paper-level graph uses the existing paper records and evidence in the [relationship index](../metadata/graph_edges.json). The [source ledger](../metadata/source_references.json) retains individual bibliography numbers. Citation counts in this report cover the indexed collection. In the JSON, use the edge-level `directed` field when importing mixed relationships into another tool.

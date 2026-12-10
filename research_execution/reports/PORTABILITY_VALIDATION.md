# Portability validation record

Local technical validation on Intel Core i5-1335U, Python 3.12.3, PyTorch 2.5.1+cpu and NumPy 1.26.4. The checks used temporary writable directories, separate from the previous research reports. CUDA and a real Kaggle session were unavailable in this validation.

| Check | Observed result |
| --- | --- |
| Notebook 01 pause | Ran the notebook code cells on local CPU. Paused after three completed epochs across the target/reference pool and saved two model checkpoint files. |
| Artifact transfer and resume | Archived the paused run, extracted it into a separate input directory, and restored it into another writable output root through the notebook input path. The remaining epochs and scoring completed and the evidence manifest verified. |
| Independent software replay | A fresh run of the same source/config/runtime exactly matched 115 arrays, resolved roles, metrics and quantizer metadata. Array parity includes raw scores, predictions and decisions. |
| Negative evidence check | Modifying a processed result in a copy of the completed bundle caused verification to fail. Checking A2 returned the expected blocked status and exit code. |
| Notebook 02 cached-source preflight | Ran the notebook code cells locally with the verified CIFAR-100 archive. It recorded source, dataset and fixture evidence while retaining the blocked historical gate. |
| Source retrieval on a clean path | Ran the CLI with an empty cache and source fetching enabled. All fetched source digests matched, the example split fixture regenerated without a CIFAR archive, and the preflight retained the blocked historical gate. It took 12.3 seconds in this run. |

The local pause took **4.4 seconds**, the restored completion **6.7 seconds**, and the independent fresh run **8.9 seconds** including process startup. The completed run occupied approximately **252 KiB** on disk. The historical preflight with the local archive recorded **13.9 seconds**. These are local technical costs only. Use measured partner-device times for GPU allocation and a real CIFAR pilot for scientific-run estimates. [Prior historical CPU fixture and cost discussion](../reproduction/REPRODUCTION_COMPARISON.md)

These results do not clear the historical P093/P153 gates or validate rare-FPR estimates. The trained artifact in each smoke is an explicitly synthetic tiny-network checkpoint. No historical or main research experiment was launched. [Run status contract](../REPRODUCIBILITY_GUIDE.md) · [Stage disposition](../configs/stages.json)

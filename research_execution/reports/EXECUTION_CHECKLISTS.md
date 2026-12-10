# Partner execution checklists

These checklists accompany the stage handoff. Review each applicable section before starting that stage. Record the code revision, frozen configuration and output destination together. [Alignment matrix](../RESEARCH_ALIGNMENT_MATRIX.md) · [Kaggle execution](../KAGGLE_EXECUTION_GUIDE.md)

## 1. Portable smoke · V1/V2/B1 support

- [ ] Confirm mapping to RQ1/RQ2/RQ4 and C1/C2 in `configs/smoke.json`. This is a technical fixture.
- [ ] Verify code transfer digest. Run CPU first. Select CUDA explicitly for the GPU check and confirm detection. Keep the runtime fixed during a pause/resume pair.
- [ ] Review inputs and roles. The synthetic fixture has four labels, 64 membership candidates, 32 separate threshold records, 24 population records and 32 untouched utility records. Target training uses 32 membership records. Four complementary reference masks place each candidate in half the reference training sets. The model is a tiny convnet. The paired transforms use symmetric per-output-channel RTN at W8/4/3/2 with FP activations and a quantized head. Score modes and synthetic 10%/25% threshold levels are fixed by the config.
- [ ] Run the smoke with an epoch budget of three. Confirm the paused status and presence of checkpoints, then save the whole run externally. Resume in a different writable directory from the saved bundle and run a fresh independent execution. Verify the finished manifest and exact array parity.
- [ ] Check identity, finite predictions and scores, recorded quantization ranges, separate group TPR/FPR and raw counts, four-way transition totals, and threshold-negative FPR. The synthetic score values establish handling and polarity on this fixture. They provide no evidence about real-classifier privacy or rare-FPR performance.
- [ ] Return the full run bundle and record stage disposition. The default fixture fits five tiny models for two epochs each. Use the [measured local fixture record](PORTABILITY_VALIDATION.md) for CPU budgeting. Measure the same GPU smoke before estimating Kaggle capacity.

## 2. Historical preflight · A1/A2 and V1

- [ ] Confirm P093 **BRECQ W4A32** and P153 **PQ W4A4** remain separate. Use the pinned source cache plus optional official CIFAR-100 Python archive. Validate checksums and package versions before executing components.
- [ ] Review [P093 configuration and evidence](../reproduction/P093_REPRODUCTION.md) and [P153 configuration and evidence](../reproduction/P153_REPRODUCTION.md). These contain the RQ/contribution mappings via [A1/A2](../RESEARCH_ALIGNMENT_MATRIX.md), splits, architectures, target/reference construction, attacks, expected metrics and unresolved details.
- [ ] Run Notebook 02 or `scripts.preflight_reproduction` on CPU with its own output directory. Collect runtime, source digests, fixture outputs and logs. A successful preflight records known negatives without describing either historical experiment as reproduced.
- [ ] Review clipping, scale/zero points, head/activation treatment, membership orientation and the actual operating point. Record any difference across runtimes. Historical author artifacts and settings remain subject to their separate gates.
- [ ] Use measured [historical fixture costs](../reproduction/REPRODUCTION_COMPARISON.md) only to budget the bounded preflight or to illustrate workload size. Before actual historical training, reproduce a matching GPU pilot timing and estimate the full unique trainings, quantizer fits and query passes. Return preflight evidence before allocating paper-scale compute.

## 3. Historical A1/A2 execution · blocked

- [ ] Keep this stage disabled while the [historical blockers](../reproduction/REPRODUCTION_FAILURES.md) stand. Confirm the intended P093 author/reconstructed protocol, and P153 table revision, quantizer implementation and endpoint semantics.
- [ ] Freeze separate recipes, explicit dataset and target/reference IDs, historical attack settings, runtime estimate and expected checkpoints/raw scores. Resolve whether each run is an exact reproduction or a labeled protocol reconstruction.
- [ ] Require a passing numerical preflight for the intended constitutive source. Provide the partner with the frozen commands and storage budget before starting. Return separately manifested inputs, checkpoints, raw data and achieved TPR/FPR for each paper for an independent repeat and team review.

## 4. CIFAR pilot, main C1/C2 and C3 · blocked

- [ ] **B1 pilot.** Wait for the historical/quantizer gates. Confirm the actual CIFAR-10/ResNet-18 config, 3 target seeds and starting 8–16 reference models, chosen learned PTQ, and independent data roles. Measure actual training/quantization/query time, peak RAM/VRAM and artifact bytes on the partner GPU. Freeze budget/stability and statistical criteria before the final audit.
- [ ] **D1–D4.** Verify immutable dataset and group definitions, FP parents, calibration provenance, attack settings, threshold roles and per-record IN/OUT counts. Confirm calibrated/reportable FPRs, raw outputs and resume/export scope against the measured pilot. Include group TPR and FPR separately, paired transitions and uncertainty. An unsupported tail or failed reference stability remains visible in the results.
- [ ] **F1–F3.** Lock independent utility-selection rules and overlap tolerances before evaluating the test data. Add DP only with approved compute and verifiable accounting. Any packed execution/latency comparison requires a verified backend. Keep empirical privacy metrics and formal guarantees distinct.
- [ ] **Completion.** Review validation evidence and raw outputs, rerun independently, compare and investigate differences, and record both team members' disposition. Do this before promoting any result. The blocked stages have no executable production config or issued commands in this snapshot. C4 remains deferred pending E1.

# Dataset setup and Stage C roles

Use the canonical Toronto CIFAR **Python archives**. An archive found in the configured cache or supplied as `--archive` must pass the publisher MD5 before parsing. SHA-256 identifies the specific bytes used. The code records the canonical filename and origin and preserves the publisher row order. [CIFAR releases and file format](https://www.cs.toronto.edu/~kriz/cifar.html)

| Stage | Archive | Publisher MD5 | Official records |
| --- | --- | --- | --- |
| CIFAR-10 feasibility | `cifar-10-python.tar.gz` | `c58f30108f718f92721af3b95e74349a` | 50,000 train and 10,000 test. Five numbered train batches in publisher order. |
| CIFAR-100 main audit | `cifar-100-python.tar.gz` | `eb9058c3a382ffc7106e4002c42a8d85` | 50,000 train and 10,000 test. Fine labels specify the 100 classes. |

From the project directory, use `python -m scripts.stage_a5 prepare --dataset cifar10 --archive <archive> --output <new-output>` or set the configured path in [EXPERIMENT_CONFIG.yaml](EXPERIMENT_CONFIG.yaml). The loader checks an explicit path first, then the configured cache and the verified historical archive location. An invalid cached file fails validation. The `--download` option is opt-in, applies only when there is no local archive, and verifies bytes before publication. The pipeline does not create a second unpacked or transformed dataset.

## Role and identity contract

The proposed standardized protocol uses 40,000 official-training records in the membership universe plus 1,024 disjoint PTQ calibration records, 3,976 utility-selection records and 5,000 attack-threshold records. Each target trains on a class-balanced half of the membership universe (20,000 members, 20,000 nonmembers). The final predictive test uses the official 10,000 test records. Calibration and threshold records are held out of target training. Separate historical recipes continue to use their own roles. [Proposal §8C](../RESEARCH_GAP_AND_PROPOSAL.md#stage-c--standardized-data-roles-and-threat-models)

- An ID is `<dataset>/<official_split>/<00000-based-row-index>`. Each role stores official row indices alongside its official split context. Different datasets and official splits have different namespaces.
- If there are no exact duplicates, the planner produces a **candidate** role assignment using stable class-stratified proportional allocation with seeded tie-breaking. It stores private per-target member/nonmember IDs and a reference Boolean mask with candidate IDs and IN/OUT counts. For the documented online design, the candidate pool is the membership universe plus the threshold pool. Each reference gets 20,000 IDs; per-candidate counts differ by at most one. With eight references that gives three or four IN fits per candidate. The configured dev seeds and initial reference count are infrastructure defaults for review. Threshold-score validity and adequate effective reference count still require the proposed shadow and attack-development checks.
- Keep `team-private/` membership labels and reference masks away from attack development that requires blinded target labels. Release only the data roles permitted by the intended threat model. Verify the role manifest hash when transferring it. Reuse one reviewed manifest for all precision variants of the same target.

## Duplicate and leakage gate

Preparation hashes each raw image's 3,072 pixel bytes before assigning any experiment roles, across train and test and independent of labels. It reports exact matches, cross-official-split matches and label conflicts in `duplicate-audit.json`. These are exact-content checks; visually similar images with different bytes require a separately specified similarity protocol.

The local canonical CIFAR-10 archive had zero byte-identical duplicate groups and produced a 40,000/1,024/3,976/5,000 candidate split with all 10,000 official test records intact. **When exact duplicates exist, prepare exits 2 and writes no experiment split or membership labels.** Silent removal would break the prescribed totals and could change the evaluation population. CIFAR-100 had 26 duplicate groups locally, including 10 across official train/test. Review the affected IDs and approve an explicit quarantine policy and revised counts, or a separately versioned deduplicated benchmark with a documented change in estimand, before generating real roles. Do not reassign train examples into the official test set or replace the held-out split without review. [Measured infrastructure findings](reports/A5_VALIDATION.md)

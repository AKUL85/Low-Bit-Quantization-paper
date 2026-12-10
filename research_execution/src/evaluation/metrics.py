import numpy as np


def operating_point(scores, labels, fpr):
    """Select an independent threshold with strict score > threshold and a bounded empirical FPR."""
    if not 0 <= fpr < 1 or not np.isfinite(scores).all():
        raise ValueError("Invalid FPR or nonfinite scores")
    negatives = np.sort(scores[~labels])[::-1]
    if not len(negatives):
        raise ValueError("No threshold negatives")
    return float(negatives[int(np.floor(fpr * len(negatives)))])


def counts(predicted, membership):
    tp = int(np.count_nonzero(predicted & membership))
    fp = int(np.count_nonzero(predicted & ~membership))
    members = int(membership.sum())
    others = len(membership) - members
    return {"tp": tp, "fp": fp, "n_member": members, "n_nonmember": others,
            "tpr": tp / members if members else None, "fpr": fp / others if others else None}


def transitions(fp_decisions, ptq_decisions, population):
    a, b = fp_decisions[population], ptq_decisions[population]
    return {
        "both": int((a & b).sum()), "fp_only": int((a & ~b).sum()),
        "ptq_only": int((~a & b).sum()), "neither": int((~a & ~b).sum()),
    }

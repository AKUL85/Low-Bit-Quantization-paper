import numpy as np


def shuffled_group_check(membership, groups, seed, repeats):
    """Exercise a within-group permutation with fixed counts for development."""
    rng = np.random.default_rng(seed)
    strata = [np.flatnonzero(groups == value) for value in np.unique(groups)]
    movable = sum(len(ids) for ids in strata if 0 < membership[ids].sum() < len(ids))
    changed = []
    for _ in range(repeats):
        shuffled = membership.copy()
        for ids in strata:
            shuffled[ids] = rng.permutation(membership[ids])
            if shuffled[ids].sum() != membership[ids].sum():
                raise ValueError("Permutation changed a group member count")
        changed.append(int(np.count_nonzero(membership != shuffled)))
    return {"repeats": repeats, "movable_records": movable,
            "min_changed": min(changed), "max_changed": max(changed)}

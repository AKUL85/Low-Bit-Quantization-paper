"""Deterministic Stage C roles, only after exact-duplicate preflight."""
import numpy as np


def stratified_take(ids, labels, size, rng):
    groups = [ids[labels[ids] == value] for value in np.unique(labels[ids])]
    quotas = np.array([len(group) for group in groups]) * size
    take, remainder = np.divmod(quotas, len(ids))
    order = np.lexsort((rng.permutation(len(groups)), -remainder))
    take[order[:size - int(take.sum())]] += 1
    chosen, unchosen = [], []
    for group, count in zip(groups, take):
        group = rng.permutation(group)
        chosen.append(group[:count])
        unchosen.append(group[count:])
    return np.sort(np.concatenate(chosen)), np.sort(np.concatenate(unchosen))


def plan_roles(labels, protocol, config):
    if protocol["reference_candidate_roles"] != ["membership_universe", "attack_threshold"]:
        raise ValueError("The Stage C schedule requires membership and threshold candidate pools.")
    sizes = [protocol[key] for key in ("membership_universe", "calibration", "utility_selection", "attack_threshold")]
    if min(sizes) < 1 or sum(sizes) != len(labels) or protocol["target_train"] * 2 != sizes[0]:
        raise ValueError("Configured Stage C sizes must fill the official train split with a half-membership assignment.")
    target_seeds = config["target_seeds"]
    if not target_seeds or len(set(target_seeds)) != len(target_seeds):
        raise ValueError("Supply distinct target seeds.")
    rng = np.random.default_rng(config["partition_seed"])
    u, rest = stratified_take(np.arange(len(labels)), labels, sizes[0], rng)
    cal, rest = stratified_take(rest, labels, sizes[1], rng)
    select, threshold = stratified_take(rest, labels, sizes[2], rng)
    roles = {"membership_universe": u, "calibration": cal,
             "utility_selection": select, "attack_threshold": threshold}
    if len(np.unique(np.concatenate(list(roles.values())))) != len(labels):
        raise ValueError("Train roles must be disjoint and exhaustive.")
    targets = {}
    for seed in target_seeds:
        inside, outside = stratified_take(u, labels, protocol["target_train"], np.random.default_rng(seed))
        targets[str(seed)] = {"member_ids": inside, "nonmember_ids": outside}

    candidates = np.sort(np.concatenate([u, threshold]))
    ref_rng = np.random.default_rng(config["reference_seed"])
    count = config["reference_count"]
    capacity = protocol["reference_train"]
    if count < 2 or not 0 < capacity < len(candidates):
        raise ValueError("Invalid reference pool size.")
    base, remainder = divmod(count * capacity, len(candidates))
    if base < 1 or base + bool(remainder) >= count:
        raise ValueError("Every candidate needs an IN and an OUT reference.")
    keep = np.zeros((count, len(candidates)), dtype=bool)
    loads = np.zeros(count, dtype=int)
    for i, candidate in enumerate(ref_rng.permutation(len(candidates))):
        degree = base + int(i < remainder)
        chosen = np.lexsort((ref_rng.random(count), loads))[:degree]
        loads[chosen] += 1
        keep[chosen, candidate] = True
    totals = keep.sum(axis=0)
    if not np.all(loads == capacity) or totals.max() - totals.min() > 1:
        raise ValueError("Reference capacity or inclusion balance failed.")
    if len({row.tobytes() for row in keep}) != count:
        raise ValueError("Repeated reference training sets.")
    return roles, targets, candidates, keep

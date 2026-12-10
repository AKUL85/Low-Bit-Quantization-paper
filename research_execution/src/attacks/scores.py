"""Score-only development variants. Historical scorers remain source-specific."""
import numpy as np


def log_confidence(logits, labels):
    true = logits[np.arange(len(labels)), labels]
    return (true - np.logaddexp.reduce(logits, axis=-1)).astype(np.float64)


def log_odds(logits, labels):
    wrong = logits.astype(np.float64).copy()
    wrong[np.arange(len(labels)), labels] = -np.inf
    return logits[np.arange(len(labels)), labels] - np.logaddexp.reduce(wrong, axis=-1)


def lira(query, references, keep, online, variance_floor):
    """Gaussian log density ratio online, standardized high-confidence tail offline."""
    def stats(mask):
        count = mask.sum(axis=0)
        if np.any(count < 2):
            raise ValueError("At least two usable scores per required reference condition")
        mean = (references * mask).sum(axis=0) / count
        variance = (np.square(references - mean) * mask).sum(axis=0) / count
        return mean, np.maximum(variance, variance_floor)

    center_out, var_out = stats(~keep)
    distance_out = (query - center_out) / np.sqrt(var_out)
    if not online:
        return distance_out
    center_in, var_in = stats(keep)
    return 0.5 * (np.log(var_out / var_in) + distance_out ** 2 - ((query - center_in) ** 2 / var_in))


def rmia_online(target_logp, ref_logp, keep, query_ids, population_ids, gamma):
    """Compare online population-normalized ratios under balanced inclusion."""
    count = keep.sum(axis=0)
    if not np.all((count > 0) & (count * 2 == keep.shape[0])):
        raise ValueError("Online fixture RMIA requires balanced IN and OUT scores")
    normalized = target_logp - (np.logaddexp.reduce(ref_logp, axis=0) - np.log(ref_logp.shape[0]))
    population = np.sort(normalized[population_ids])
    return np.searchsorted(population, normalized[query_ids] - np.log(gamma), side="right") / len(population)

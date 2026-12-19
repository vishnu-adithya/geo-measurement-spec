"""Reference implementation of the GEO measurement spec. Python 3 standard library only."""
import itertools
import statistics as st


def jaccard(a, b):
    """Overlap of two sets. Returns None when both are empty (nothing to compare)."""
    a, b = set(a), set(b)
    if not a and not b:
        return None
    return len(a & b) / len(a | b)


def rbo(ranked_a, ranked_b, k=5, p=0.9):
    """Rank-biased overlap of two ranked lists, truncated at depth k and normalised
    so that two identical lists score 1.0. Higher p spreads weight deeper down the list."""
    a, b = list(ranked_a)[:k], list(ranked_b)[:k]
    if not a and not b:
        return None
    score, weight_sum = 0.0, 0.0
    for d in range(1, k + 1):
        w = p ** (d - 1)
        score += w * len(set(a[:d]) & set(b[:d])) / d
        weight_sum += w
    return score / weight_sum


def mean_ignoring_none(values):
    vals = [v for v in values if v is not None]
    return st.mean(vals) if vals else None


def noise_floor(daily_sets):
    """Same prompt, same model, different days.
    daily_sets: {date: set_of_brands}. Returns the mean pairwise Jaccard over all day pairs."""
    days = sorted(daily_sets)
    return mean_ignoring_none(jaccard(daily_sets[x], daily_sets[y])
                              for x, y in itertools.combinations(days, 2))


def variant_similarity(base_by_day, variant_by_day):
    """Base prompt vs variant prompt, same model, compared on the same day, then averaged."""
    days = sorted(set(base_by_day) & set(variant_by_day))
    return mean_ignoring_none(jaccard(base_by_day[d], variant_by_day[d]) for d in days)


def verdict(similarity, floor, margin=0.1):
    """A rewrite is a real lever only if it lowers similarity clearly below the noise floor."""
    excess = floor - similarity
    if excess >= margin:
        return "real"
    if excess > 0.02:
        return "marginal"
    return "noise"


def within_between(sets_by_need):
    """sets_by_need: {need: [set, set, ...]} (one set per prompt variant, same model and day).
    Returns (within, between, ratio). within = mean overlap between variants of the same need;
    between = mean overlap across different needs."""
    within, between = [], []
    for sets in sets_by_need.values():
        within += [jaccard(x, y) for x, y in itertools.combinations(sets, 2)]
    for n1, n2 in itertools.combinations(sets_by_need, 2):
        between += [jaccard(x, y) for x in sets_by_need[n1] for y in sets_by_need[n2]]
    w, b = mean_ignoring_none(within), mean_ignoring_none(between)
    ratio = (w / b) if (w is not None and b) else None
    return w, b, ratio

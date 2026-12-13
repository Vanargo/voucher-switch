"""Fixed-list contrasts. Equations and decision rules in docs/protocol.md §§3–6."""
from math import sqrt
from statistics import NormalDist

import numpy as np

PAIRS = ("U-P", "U-R", "P-R")
CASES = ("main", "simple", "distinct")
BUDGETS = (5, 10, 20, 30, 50)
DEMO = ([1, 1, 0, 0, 1, 1, 0, 0], [1, 1, 1, 1, 0, 0, 0, 0],
        [1, 0, 1, 0, 1, 0, 1, 0], [0, 0, 0, 1, 1, 0, 0, 0])


def status(pair, identical, estimate, variance, events, primary):
    if identical:
        return 0., 0., "same"
    if estimate is None:
        return None, None, "missing_arm"
    if variance is None:
        return None, None, "small_arm"
    if min(events) < 20:
        return None, None, "rare"
    if variance <= 0:
        return None, None, "zero_variance"
    scale = NormalDist().inv_cdf(1 - .025 / (3 if primary else 1))
    half = scale * sqrt(variance)
    low, high = estimate - half, estimate + half
    return low, high, pair[0] if low > 0 else pair[2] if high < 0 else "unclear"


def estimate_by_group(d, t, y, groups):
    effects, variances, counts = [], [], [0, 0]
    z = d * y
    for group in np.unique(groups):
        weight = np.mean(groups == group)
        for arm in (0, 1):
            values = z[(groups == group) & (t == arm)]
            counts[arm] += int(np.count_nonzero(values))
            if len(values):
                effects.append(weight * (2 * arm - 1) * values.mean())
            if len(values) > 1:
                variances.append(weight**2 * values.var(ddof=1) / len(values))
    size = 2 * len(np.unique(groups))
    point = float(sum(effects) * 10000) if len(effects) == size else None
    var = float(sum(variances) * 1e8) if len(variances) == size else None
    return point, var, counts


def bounds(d, t, y):
    a = d * np.where(t, y - 1, -y)
    b = a + d
    return tuple(float(x.mean() * 10000) for x in (np.minimum(a, b), np.maximum(a, b)))


def compare(u, p, t, y, groups, case="demo", primary=False, ties=(0, 0)):
    u, p, t, y, groups = map(np.asarray, (u, p, t, y, groups))
    n = len(t)
    if not n or any(v.shape != (n,) for v in (u, p, t, y, groups)):
        raise ValueError("inconsistent observation vectors")
    if any(not np.isin(v, (0, 1)).all() for v in (u, p, t, y)) or u.sum() != p.sum():
        raise ValueError("expected binary inputs and equal budgets")
    u, p, t, y = [v.astype(float) for v in (u, p, t, y)]
    k = int(u.sum())
    only = int((u > p).sum())
    base = dict(case=case, n=n, k=k)
    cells = []
    for h in np.unique(groups):
        for arm in (0, 1):
            for a in (0, 1):
                for b in (0, 1):
                    mask = (groups == h) & (t == arm) & (u == a) & (p == b)
                    cells.append(dict(**base, group=int(h), t=arm, u=a, p=b,
                                      count=int(mask.sum()), events=int(y[mask].sum())))
    rows = []
    for scenario, g in (("S0", np.zeros(n)), ("S1", groups), ("S2", None)):
        for pair, d in zip(PAIRS, (u-p, u-k/n, p-k/n)):
            point = var = added = removed = None
            if g is None:
                low, high = bounds(d, t, y)
                state = "bounds" if d.any() else "same"
                kind = "possible"
            else:
                point, var, events = estimate_by_group(d, t, y, g)
                low, high, state = status(pair, not d.any(), point, var, events, primary)
                if state == "same":
                    point = var = 0.
                kind = ("exact" if state == "same" else "unavailable" if low is None
                        else "family95" if primary else "descriptive95")
                if pair == "U-P":
                    added = estimate_by_group(np.maximum(d, 0), t, y, g)[0]
                    removed = estimate_by_group(np.minimum(d, 0), t, y, g)[0]
                    if state == "same":
                        added = removed = 0.
            switch = pair == "U-P"
            rows.append(dict(**base, scenario=scenario, pair=pair, primary=int(primary),
                             replacements=only if switch else None, both=k-only if switch else None,
                             neither=n-k-only if switch else None, changed_share=2*only/n if switch else None,
                             replaced_share=only/k if switch and k else None, tie_u=ties[0], tie_p=ties[1],
                             estimate=point, variance=var, low=low, high=high, kind=kind, status=state,
                             added=added, removed=removed, unit="responses_per_10000_records"))
    return rows, cells


def summary(rows):
    primary = {(r["scenario"], r["pair"]): r for r in rows if r["primary"]}
    if not primary:
        return {}
    a, b = [primary[s, "U-P"] for s in ("S0", "S1")]
    valid = {"U", "P", "unclear", "same"}
    complete = all(x["status"] in valid for x in (a, b))
    reasons = []
    for s in ("S0", "S1"):
        for p in ("U-P", "U-R"):
            if primary[s, p]["status"] != "U":
                reasons.append(s + " " + p)
    for r in rows:
        if r["case"] in ("simple", "distinct") and r["pair"] == "U-P" and r["scenario"] != "S2":
            if r["estimate"] is None or r["estimate"] < 0 or r["status"] not in valid:
                reasons.append(r["case"] + " " + r["scenario"])
    return dict(h1=b["status"] == "U" if b["status"] in valid else None,
                h2=a["status"] != b["status"] if complete else None,
                sign_change=bool(a["estimate"]*b["estimate"] < 0) if complete else None,
                width_change=(b["high"]-b["low"])-(a["high"]-a["low"]) if complete else None,
                failed=reasons)

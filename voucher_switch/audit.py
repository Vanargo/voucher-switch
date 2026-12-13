"""Audit binary outcome cells with exact rational arithmetic, independently of row estimates."""
from fractions import Fraction as F
from math import sqrt

from scipy.special import ndtri


def require(ok, label):
    if not ok:
        raise ArithmeticError(label)


def equal(x, ref, name):
    if ref is None or x is None or isinstance(ref, str):
        require(x == ref, name)
    else:
        require(abs(x - float(ref)) <= 1e-9 * (1 + abs(float(ref))), name)


def audit(rows, cells):
    keys = {(c["case"], c["k"]) for c in cells}
    require(keys and keys == {(r["case"], r["k"]) for r in rows}, "cases")
    for case, k in keys:
        table = [c for c in cells if (c["case"], c["k"]) == (case, k)]
        n = sum(c["count"] for c in table)
        h = {c["group"] for c in table}
        require(len(table) == len(h)*8 == len({(c["group"], c["t"], c["u"], c["p"]) for c in table}), "cells")
        for c in table:
            require(c["n"] == n and 0 <= c["events"] <= c["count"] and
                    all(c[key] in (0, 1) for key in ("t", "u", "p")), "cell counts")
        for policy in ("u", "p"):
            require(sum(c[policy]*c["count"] for c in table) == k, "budget")
        changed = sum(c["count"] for c in table if c["u"] > c["p"])
        part = [r for r in rows if (r["case"], r["k"]) == (case, k)]
        require(len(part) == 9, "matrix")
        for s in ("S0", "S1", "S2"):
            pairs = {r["pair"]: r for r in part if r["scenario"] == s}
            require(set(pairs) == {"U-P", "U-R", "P-R"}, "pairs")
            for name, r in pairs.items():
                require(r["n"] == n, "population")
                if name == "U-P":
                    require((r["replacements"], r["both"], r["neither"]) ==
                            (changed, k-changed, n-k-changed), "membership")
                    equal(r["changed_share"], F(2*changed, n), "changed")
                    equal(r["replaced_share"], F(changed, k) if k else None, "share")
                def contrast(c):
                    values = {"U": c["u"], "P": c["p"], "R": F(k, n)}
                    return F(values[name[0]] - values[name[-1]])
                same = not any(contrast(c) * c["count"] for c in table)
                if s == "S2":
                    lower = upper = F(0)
                    for c in table:
                        for y, count in [(0, c["count"]-c["events"]), (1, c["events"])]:
                            outcomes = [contrast(c)*(y-z)*(2*c["t"]-1) for z in (0, 1)]
                            lower += min(outcomes)*count
                            upper += max(outcomes)*count
                    equal(r["low"], lower*10000/n, "minimum")
                    equal(r["high"], upper*10000/n, "maximum")
                    require(r["estimate"] is None and r["kind"]=="possible" and r["status"] == ("same" if same else "bounds"), "S2")
                    continue
                total = variance = added = removed = F(0)
                sizes, events = [], [0, 0]
                for group in ([None] if s == "S0" else h):
                    sub = [c for c in table if group is None or c["group"] == group]
                    w = F(10000*sum(c["count"] for c in sub), n)
                    for arm in (0, 1):
                        block = [c for c in sub if c["t"] == arm]
                        m = sum(c["count"] for c in block)
                        sizes.append(m)
                        if not m:
                            continue
                        first = second = F(0)
                        for c in block:
                            d = contrast(c)
                            term = d*c["events"]
                            first += term
                            second += term*d
                            if d:
                                events[arm] += c["events"]
                            contribution = term*w*(2*arm-1)/m
                            if d > 0:
                                added += contribution
                            else:
                                removed += contribution
                        total += first*w*(2*arm-1)/m
                        if m > 1:
                            variance += w*w*(second*m-first**2)/(m*m*(m-1))
                point = total if same or min(sizes) else None
                var = variance if same or min(sizes) > 1 else None
                equal(r["estimate"], point, "point")
                equal(r["variance"], var, "variance")
                if name == "U-P" and point is not None:
                    equal(r["added"], added, "added")
                    equal(r["removed"], removed, "removed")
                lo = hi = None
                if same:
                    state, lo, hi = "same", 0, 0
                elif not min(sizes):
                    state = "missing_arm"
                elif min(sizes) == 1:
                    state = "small_arm"
                elif min(events) < 20:
                    state = "rare"
                elif not variance:
                    state = "zero_variance"
                else:
                    radius = -ndtri(.05/(6 if r["primary"] else 2))*sqrt(variance)
                    lo, hi = float(total)-radius, float(total)+radius
                    state = name[0] if lo > 0 else name[-1] if hi < 0 else "unclear"
                expected = ("exact" if same else "unavailable" if lo is None
                            else "family95" if r["primary"] else "descriptive95")
                require(r["kind"] == expected, "interval label")
                equal(r["low"], lo, "low")
                equal(r["high"], hi, "high")
                equal(r["status"], state, "decision")
            if s != "S2" and all(r["estimate"] is not None for r in pairs.values()):
                equal(pairs["U-P"]["estimate"], pairs["U-R"]["estimate"]-pairs["P-R"]["estimate"], "identity")

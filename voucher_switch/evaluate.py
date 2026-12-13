"""Join frozen scores to outcomes by key. See docs/design.md, lines 11–27."""
import csv

import numpy as np

from .audit import require
from .core import BUDGETS, CASES, compare
from .data import check, groups, load
from .rank import HEADER, position, select


def evaluate(archive, folder, coupons):
    ids, x, t, y = load(archive,"test")
    g = groups(x)
    del x
    n = len(ids)
    if coupons is not None:
        check(0 <= coupons <= n, "coupons")
    index = {key:i for i,key in enumerate(ids)}
    matrices = {c:np.full((5,n),np.nan) for c in CASES}
    with (folder/"scores.csv").open(encoding="utf8",newline="") as f:
        reader = csv.reader(f, strict=True)
        require(next(reader,[]) == HEADER, "score header")
        for key,case,*values in reader:
            require(key in index and case in matrices and len(values)==5, "keys")
            i = index[key]
            require(np.isnan(matrices[case][0,i]), "duplicate")
            v = np.asarray(values,float)
            require(np.isfinite(v).all() and (0<=v[0]<=1 and 0<=v[1]<=1 and v[2] in (0,1)), "score")
            matrices[case][:,i] = v
    same = matrices["main"][2] == 1
    require(same.sum()==4388 and np.array_equal(matrices["main"][2],matrices["simple"][2]), "profiles")
    require(np.isnan(matrices["distinct"][:,same]).all() and
            np.array_equal(matrices["distinct"][:3,~same],matrices["main"][:3,~same]), "subset")
    rows,cells = [],[]
    for case, matrix in matrices.items():
        mask = ~same if case=="distinct" else np.ones(n,bool)
        keys = [ids[i] for i in np.flatnonzero(mask)]
        a,b,_,rp,ru = matrix[:,mask]
        require(np.array_equal(rp,position(keys,a)) and np.array_equal(ru,position(keys,a-b)), "ranks")
        if coupons is not None and case!="main":
            continue
        limits = BUDGETS if case=="main" else (10,)
        counts = [len(keys)*i//100 for i in limits] if coupons is None else [coupons]
        for k in counts:
            u,tu = select(ru,a-b,k)
            p,tp = select(rp,a,k)
            primary = coupons is None and case=="main" and k==n//10
            r,c = compare(u,p,t[mask],y[mask],g[mask],case,primary,(tu,tp))
            rows.extend(r)
            cells.extend(c)
    return rows,cells

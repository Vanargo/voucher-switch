"""Prediction and selection, docs/protocol.md §§2–3. No test assignments or outcomes."""
import csv
import hashlib
import warnings

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from .data import check, guard, load, overlap

HEADER = ["data_id","case","m1","m0","overlap","p","u"]


def position(ids, scores):
    check(len(ids) == len(scores) and len(ids) == len(set(ids)) and np.isfinite(scores).all(), "scores")
    keys = [s.encode("utf8") for s in ids]
    hashes = [hashlib.sha256(b"voucher-switch-v1|"+s).digest() for s in keys]
    order = sorted(range(len(ids)), key=lambda i:(-scores[i],hashes[i],keys[i]))
    ranks = np.empty(len(order), dtype=int)
    ranks[order] = np.arange(1,len(ids)+1)
    return ranks


def select(ranks, scores, k):
    check(type(k) is int and 0 <= k <= len(scores), "coupons")
    inside = ranks <= k
    if 0 < k < len(scores):
        edge = scores[ranks == k][0]
        if edge == scores[ranks == k+1][0]:
            return inside, int((scores == edge).sum())
    return inside, 0


def fit(train, t, y, features, simple, parameters):
    predictions = []
    with warnings.catch_warnings(), threadpool_limits(limits=2):
        warnings.simplefilter("error", ConvergenceWarning)
        for arm in (1,0):
            guard()
            x = train[t == arm]
            target = y[t == arm]
            if simple:
                model = LogisticRegression(C=1., solver="lbfgs", tol=.0001, max_iter=1000)
                scaler = StandardScaler(copy=False)
                scaler.fit_transform(x)
                predict = scaler.transform(features, copy=True)
            else:
                model = HistGradientBoostingClassifier(
                    loss="log_loss", learning_rate=.1, max_iter=100, max_leaf_nodes=15,
                    min_samples_leaf=50, l2_regularization=1., max_bins=255,
                    early_stopping=False, categorical_features=None, random_state=20261213)
                predict = features
            parameters["simple" if simple else "main"] = model.get_params()
            model.fit(x, target)
            prob = model.predict_proba(predict)[:,1].copy()
            check(np.isfinite(prob).all() and ((0<=prob)&(prob<=1)).all(), "probability")
            predictions.append(prob)
            del x, predict, model
            guard()
    return predictions


def generate(path, out, meta, pilot=False):
    _, train, t, y = load(path,"train")
    params = meta["parameters"] = {}
    if pilot:
        for simple in (False,True):
            fit(train[:50000],t[:50000],y[:50000],train[50000:51000],simple,params)
        return
    ids, features = load(path,"test",blind=True)
    same = overlap(train,features)
    with (out/"scores.csv").open("x", encoding="utf8",newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(HEADER)
        for simple in (False,True):
            one, zero = fit(train,t,y,features,simple,params)
            for case in (["simple"] if simple else ["main","distinct"]):
                indices = np.flatnonzero(~same) if case=="distinct" else np.arange(len(ids))
                keys = [ids[i] for i in indices]
                a,b = one[indices],zero[indices]
                rp,ru = position(keys,a),position(keys,a-b)
                writer.writerows(zip(keys,[case]*len(keys),a,b,same[indices].astype(int),rp,ru))

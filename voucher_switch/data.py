"""Validate the public release against docs/data.md. Only named ZIP members are read."""
import csv
import hashlib
import io
from zipfile import ZipFile

import numpy as np
import psutil

ZIP_HASH = "a657288e9a54539008004b321fcf986737e94aeea8468b9d70b96f6a974e73db"
BASE = "lzd_data_public/"
EXPECTED = {
    "train": (926669, 476424638, "79cb6e5c2fb7ad0c35710a84ed82275baa167647b17bf3423f402602b02b5bf0",
              903954, 205480, 11638, 6810),
    "test": (181669, 97760488, "1eec5f10b838ca3a43f6ccaf1b7af9260e300be36df452be58ee6678d7e1a326",
             179232, 94682, 3503, 2893)
}
FEATURES = [f"f{i}" for i in range(83)]
GROUPS = [[14489,13215], [60578,57538], [19615,16234]]


def guard():
    if psutil.virtual_memory().available < 2*2**30:
        raise MemoryError("reserve")


def check(ok, label):
    if not ok:
        raise ValueError(label)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def validate_zip(path):
    check(path.stat().st_size == 101629017 and digest(path) == ZIP_HASH, "ZIP")
    with ZipFile(path) as z:
        names = z.namelist()
        check(len(names) == len(set(names)) and BASE+"LICENSE" in names, "members")
        for part, (_, size, sha, *_) in EXPECTED.items():
            name = BASE+f"full_{part}set.csv"
            check(name in names and z.getinfo(name).file_size == size, "member size")
            with z.open(name) as f:
                check(hashlib.file_digest(f, "sha256").hexdigest() == sha, part)
        return z.read(BASE+"LICENSE")


def parse(f, n, blind=False):
    reader = csv.reader(f, strict=True)
    fields = next(reader, [])
    check(fields == ["data_id","label","is_treat"] + FEATURES, "header")
    key = fields.index("data_id")
    indices = [fields.index(x) for x in FEATURES]
    ids = []
    x = np.empty((n,83), dtype="<f8")
    if not blind:
        ti, yi = fields.index("is_treat"), fields.index("label")
        t, y = np.empty((2,n), dtype=np.int8)
    for i, row in enumerate(reader):
        if i % 16384 == 0:
            guard()
        check(i < n and len(row) == 86 and row[key].strip(), "row")
        ids.append(row[key])
        x[i] = [row[j] for j in indices]
        if not blind:
            check(row[ti] in ("0","1") and row[yi] in ("0","1"), "binary")
            t[i], y[i] = row[ti], row[yi]
    check(len(ids) == n == len(set(ids)), "keys")
    for start in range(0,n,16384):
        block = x[start:start+16384]
        check(np.isfinite(block).all(), "features")
        block[block == 0] = 0.
    return (ids, x) if blind else (ids, x, t, y)


def load(path, part, blind=False):
    with ZipFile(path) as z, z.open(BASE+f"full_{part}set.csv") as f:
        return parse(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""), EXPECTED[part][0], blind)


def fingerprints(x):
    return [hashlib.sha256(row).digest() for row in x]


def overlap(train, test):
    index = {fp:i for i,fp in enumerate(fingerprints(train))}
    same = np.zeros(len(test), bool)
    for i,fp in enumerate(fingerprints(test)):
        if fp in index:
            check(np.array_equal(test[i], train[index[fp]]), "profile collision")
            same[i] = True
    check(same.sum() == 4388, "overlap")
    return same


def groups(x):
    a,b = x[:,43], x[:,44]
    check(np.isin(a,[0,1]).all() and np.isin(b,[0,1]).all() and not (a*b).any(), "groups")
    return (a+2*b).astype(int)


def inspect(path):
    license_text = validate_zip(path)
    report = {"zip":ZIP_HASH, "license_sha256":hashlib.sha256(license_text).hexdigest()}
    for part, (n, size, sha, *expected) in EXPECTED.items():
        ids, x, t, y = load(path, part)
        observed = [len(set(fingerprints(x))), int(t.sum()), int(y[t==1].sum()), int(y[t==0].sum())]
        check(observed == expected, "counts "+part)
        report[part] = dict(rows=n, bytes=size, sha256=sha, unique_profiles=observed[0],
                            assigned=observed[1], responses=observed[2:])
        if part == "train":
            train_ids, train = set(ids), x
    check(train_ids.isdisjoint(ids), "key intersection")
    report["overlap"] = int(overlap(train,x).sum())
    g = groups(x)
    counts = [[int(((g==h)&(t==a)).sum()) for a in (1,0)] for h in range(3)]
    check(counts == GROUPS, "group counts")
    report["groups"] = counts
    means = [x[t==a].mean(axis=0) for a in (1,0)]
    scale = np.sqrt((x[t==1].var(axis=0)+x[t==0].var(axis=0))/2)
    diff = np.abs(means[0]-means[1])
    report["standardized"] = np.divide(diff,scale,out=np.zeros_like(diff),where=scale>0).tolist()
    a = np.array(counts)
    expected = np.outer(a.sum(axis=1), a.sum(axis=0))/a.sum()
    report["chi2"] = float((((a-expected)**2)/expected).sum())
    return report, license_text

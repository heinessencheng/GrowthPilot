"""Hillstrom 两周 ITT，独立于淘宝队列。"""

import csv, gzip, hashlib, urllib.request
from pathlib import Path
import numpy as np
from scipy import stats

URL = "https://github.com/maks-sh/scikit-uplift-data/releases/download/hillstrom-v1/hillstorm_no_indices.csv.gz"


def holm(ps):
    order = np.argsort(ps)
    out = np.empty(len(ps))
    out[order] = np.minimum(
        1, np.maximum.accumulate(np.array(ps)[order] * np.arange(len(ps), 0, -1))
    )
    return out.tolist()


def analyze():
    f = Path("hillstrom.csv.gz")
    if not f.exists():
        urllib.request.urlretrieve(URL, f)
    if hashlib.md5(f.read_bytes()).hexdigest() != "a68a81291f53a14f4e29002629803ba3":
        raise ValueError("实验文件与 scikit-uplift v1 不一致")
    with gzip.open(f, "rt") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 64000 and all(len(r) == 12 and all(r.values()) for r in rows)

    def col(k):
        return np.array([r[k] for r in rows])

    def num(k):
        return col(k).astype(float)

    arms = [col("segment") == s for s in ["No E-Mail", "Mens E-Mail", "Womens E-Mail"]]
    sizes = [int(a.sum()) for a in arms]
    assert sizes == [21306, 21307, 21387]
    outcomes = [num(k) for k in ["visit", "conversion", "spend"]]
    assert np.array_equal(outcomes[1], outcomes[2] > 0)
    assert all(np.isin(x, [0, 1]).all() for x in outcomes[:2])
    features = [num(k) for k in ["recency", "history", "mens", "womens", "newbie"]]
    features.extend(
        (col(k) == v).astype(float)
        for k in ["channel", "zip_code"]
        for v in np.unique(col(k))
    )
    pairs = [(1, 0), (2, 0), (1, 2)]

    def smd(x):
        return max(
            abs(x[a].mean() - x[b].mean())
            / np.sqrt((x[a].var(ddof=1) + x[b].var(ddof=1)) / 2)
            for i, j in pairs
            for a, b in [(arms[i], arms[j])]
        )

    balance = [[*(x[a].mean() for a in arms), smd(x)] for x in features]
    means = [[x[a].mean() for a in arms] for x in outcomes]
    rng = np.random.default_rng(2026)

    # 对组内消费额频数做多项重采样，等价于有放回抽取等量用户，含零消费
    def boot(x):
        values, counts = np.unique(x, return_counts=True)
        return rng.multinomial(len(x), counts / len(x), size=5000) @ values / len(x)

    draws = [boot(outcomes[2][a]) for a in arms]
    results = []
    for k, x in enumerate(outcomes):
        for i, j in pairs:
            a, b = x[arms[i]], x[arms[j]]
            d = a.mean() - b.mean()
            se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
            if k < 2:
                pool = (a.sum() + b.sum()) / (len(a) + len(b))
                p = 2 * stats.norm.sf(
                    abs(d) / np.sqrt(pool * (1 - pool) * (1 / len(a) + 1 / len(b)))
                )
                ci = [d - 1.96 * se, d + 1.96 * se]
                bc = []
            else:
                test = stats.ttest_ind(a, b, equal_var=False)
                p = test.pvalue
                ci = list(test.confidence_interval())
                bc = np.quantile(draws[i] - draws[j], [0.025, 0.975]).tolist()
            results.append(
                dict(d=d, rel=d / b.mean(), p=p, ci=ci, boot=bc, total=d * len(a))
            )
    for r, q in zip(results, holm([r["p"] for r in results])):
        r["adj"] = q
    # 分层内的购买率差，再检验两层之差，相当于线性概率模型的交互项
    sub = []
    for mask in [
        features[0] <= 6,
        features[1] >= 200,
        features[2] == 1,
        features[3] == 1,
        features[4] == 1,
        col("channel") == "Web",
    ]:
        for i in [1, 2]:
            vals = []
            for group in [mask, ~mask]:
                a, b = [outcomes[1][arms[j] & group] for j in [i, 0]]
                vals.append(
                    [
                        len(a),
                        len(b),
                        a.mean() - b.mean(),
                        a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b),
                    ]
                )
            z = (vals[0][2] - vals[1][2]) / np.sqrt(vals[0][3] + vals[1][3])
            sub.append(dict(vals=vals, p=2 * stats.norm.sf(abs(z))))
    for r, q in zip(sub, holm([r["p"] for r in sub])):
        r["adj"] = q
    return dict(
        sizes=sizes,
        srm=stats.chisquare(sizes).pvalue,
        balance=balance,
        means=means,
        results=results,
        sub=sub,
    )


if __name__ == "__main__":
    d = analyze()
    print(d["srm"], max(x[-1] for x in d["balance"]), d["means"])
    for x in d["results"]:
        print(
            *[round(float(x[k]), 5) for k in ("d", "rel", "p", "adj", "total")],
            np.round(x["ci"], 5),
            np.round(x["boot"], 5)
        )
    for x in d["sub"]:
        print(np.round([z[2] for z in x["vals"]] + [x["p"], x["adj"]], 5))

import sqlite3, csv, json, urllib.request, pathlib

if not pathlib.Path("sample.csv").exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/OrzPiggy/UserBehavior/master/UserBehavior.csv",
        "sample.csv",
    )
import hashlib

if (
    hashlib.sha256(pathlib.Path("sample.csv").read_bytes()).hexdigest()
    != "0c6c279e05316abe5990536bff9b88e606383f2d242dd9ff330cfccaf1d5b125"
):
    raise ValueError("样本版本变更，请核查来源")
# 在内存中导入行为日志，SQL 生成浏览路径和独立的首次加购队列。
db = sqlite3.connect(":memory:")
db.execute("create table raw(u int,i int,c int,b text,t int)")
db.executemany("insert into raw values(?,?,?,?,?)", csv.reader(open("sample.csv")))
db.executescript(open("sql/funnel.sql", encoding="utf8").read())
q = lambda sql: db.execute(sql).fetchall()
print(q("select count(*),count(distinct u) from e"))
print(
    q(
        "select count(*),count(a),count(paid),count(bought),count(fav),count(distinct u) from paths"
    )
)
print(
    q(
        "select c,count(*),count(a),count(paid) from paths group by c order by 2 desc limit 8"
    )
)
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

# risk 列顺序为用户、商品、加购时间、四个特征和标签。ID 不参与训练。
r = np.array(q("select * from risk"))
x = np.log1p(r[:, 3:-1])
y = r[:, -1]
# 北京时间 11 月 29 日隔离一天，保证训练标签在验证开始前可用。
tr = r[:, 2] < 1511884800
te = r[:, 2] >= 1511971200
model = LogisticRegression().fit(x[tr], y[tr])
p = model.predict_proba(x[te])[:, 1]
print(len(r), tr.sum(), te.sum(), y[te].mean(), roc_auc_score(y[te], p))
groups = []
for ix in np.array_split(np.argsort(-p), 3):
    groups.append([len(ix), p[ix].mean(), y[te][ix].mean(), len(set(r[te][ix, 0]))])
print(groups)
rows = q(
    "select c,(v-1511539200)/86400,(v-1511539200)%86400/3600,a-v,paid-v,bought-v,fav-v,dense_rank() over(order by u) from paths"
)
assert all(not z[4] or 0 < z[3] < z[4] <= 86400 for z in rows)
from sklearn.metrics import average_precision_score

assert len(rows) == 61765 and q(
    "select count(*) from (select distinct u,i from paths)"
)[0][0] == len(rows)
assert (tr.sum(), te.sum(), sum(1 - y[te])) == (2119, 1909, 64)
assert r[tr, 2].max() + 86400 < r[te, 2].min()
assert all(
    0 <= z[1] < 8 and all(d is None or 0 < d <= 86400 for d in z[3:7]) for z in rows
)


# 仅嵌入汇总结果，无用户或商品明细。索引依次为组合、人数
def stats(rs, h):
    def hit(z, k):
        return z[k] is not None and z[k] <= h * 3600

    def size(items):
        return [len(items), len({z[7] for z in items})]

    seg = [[] for _ in range(4)]
    for z in rs:
        seg[3 if hit(z, 5) else 0 if hit(z, 3) else 1 if hit(z, 6) else 2].append(z)

    def counts(items):
        return [len(items), *[sum(hit(z, k) for z in items) for k in (3, 4, 5)]]

    return dict(
        path=[size(rs)] + [size([z for z in rs if hit(z, k)]) for k in (3, 4, 5)],
        seg=list(map(size, seg)),
        days=[counts([z for z in rs if z[1] == i]) for i in range(8)],
        hours=[counts([z for z in rs if z[2] // 6 == i]) for i in range(4)],
    )


# 以同一批首次浏览组合比较三个窗口，0 表示全部品类。
cube = {}
for c in [0] + [
    a for a, in q("select c from paths group by c order by count(*) desc,c limit 20")
]:
    rs = [z for z in rows if not c or z[0] == c]
    pv = q(
        "select count(*) from e where b='pv' and t<1512230400"
        + (f" and c={c}" if c else "")
    )[0][0]
    cube[c] = dict(pv=pv, windows={h: stats(rs, h) for h in (1, 6, 24)})
assert cube[0]["windows"][24]["path"] == [
    [61765, 979],
    [517, 298],
    [40, 35],
    [770, 375],
]
assert [v["seg"][0][1] for v in cube[0]["windows"].values()] == [235, 261, 282]
assert cube[0]["windows"][24]["seg"][0][0] == 475
data = [
    cube,
    groups,
    round(roc_auc_score(y[te], p), 3),
    model.coef_[0].tolist(),
    average_precision_score(1 - y[te], 1 - p),
]
# 邮件实验独立计算，不与淘宝用户做关联。
from experiment import analyze

email = (
    pathlib.Path("web/email.js")
    .read_text(encoding="utf-8-sig")
    .replace("EMAIL_DATA", json.dumps(analyze(), allow_nan=False))
)
pathlib.Path("index.html").write_text(
    pathlib.Path("web/app.html")
    .read_text(encoding="utf8")
    .replace("EMAIL_SCRIPT", email)
    .replace("DATA_HERE", json.dumps(data, separators=(",", ":"))),
    encoding="utf8",
)

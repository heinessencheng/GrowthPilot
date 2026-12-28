# 导入构建脚本会运行完整流程，随后在同一个内存数据库中核对结果。
from build import q, np, tr, te, r, x, y, p, LogisticRegression, roc_auc_score
from sklearn.metrics import average_precision_score

for sql in [
    "select count(*),sum(t<1511539200 or t>=1512316800) from raw where u<>(select u from raw order by rowid desc limit 1)",
    "select count(*) from (select i from e group by i having count(distinct c)>1)",
    "select count(*),count(distinct u) from e where b='pv' and t<1512230400",
    "select a-v,bought-v from paths where bought and a and paid is null",
    "select count(*) from paths where bought and a is null and exists(select 1 from e where e.u=paths.u and e.i=paths.i and b='cart' and t<=v)",
    "select (v-1511539200)%86400/21600,count(*),count(bought) from paths group by 1",
    "select c,count(*),count(bought),sum(a is not null and bought is null),count(distinct case when a and bought is null then u end) from paths group by c order by 4 desc limit 6",
    "select count(*) from risk where a<1511884800 and abandoned=0",
    "select count(*) from risk where abandoned != (not exists(select 1 from e where e.u=risk.u and e.i=risk.i and b='buy' and t>a and t<=a+86400))",
]:
    print(q(sql))
for h in (1, 6, 24):
    w = h * 3600
    print(
        h,
        q(
            f"""select sum(a-v<={w}),sum(paid-v<={w}),sum(bought-v<={w}),count(distinct case when a-v<={w} then u end),count(distinct case when paid-v<={w} then u end),count(distinct case when bought-v<={w} then u end),count(distinct case when a-v<={w} and coalesce(bought-v,999999)>{w} then u end) from paths"""
        ),
    )
# 交叉比较保留或移除首日、对数小时或周期小时编码。
for train in (tr, tr & (r[:, 2] >= 1511625600)):
    for z in (
        x,
        np.c_[np.sin(r[:, 3] * np.pi / 12), np.cos(r[:, 3] * np.pi / 12), x[:, 1:]],
    ):
        model = LogisticRegression().fit(z[train], y[train])
        pred = model.predict_proba(z[te])[:, 1]
        print(
            model.coef_,
            roc_auc_score(y[te], pred),
            average_precision_score(1 - y[te], 1 - pred),
        )
# 从事件逐对扫描，不依赖 SQL 路径中间表，核对所有时间和人数
from collections import defaultdict

events = defaultdict(list)
for u, i, b, t in q("select u,i,b,t from e order by t"):
    events[u, i].append((t, b))
ref = {}
for key, ev in events.items():
    v = next((t for t, b in ev if b == "pv"), None)
    if v is None or v >= 1512230400:
        continue

    def first(kind, start):
        return next((t for t, b in ev if b == kind and start < t <= v + 86400), None)

    a = first("cart", v)
    ref[key] = (v, a, first("buy", v), first("fav", v), first("buy", a) if a else None)
assert ref == {
    (u, i): tuple(z) for u, i, *z in q("select u,i,v,a,bought,fav,paid from paths")
}
assert len({i for u, i in ref}) == 53615
assert round(roc_auc_score(y[te], p), 3) == 0.652
assert q(
    "select count(*) from risk where abandoned != (not exists(select 1 from e where e.u=risk.u and e.i=risk.i and b='buy' and t>a and t<=a+86400))"
) == [(0,)]
print("Independent paths and labels OK")
print(
    q(
        "select count(*) from paths where bought and a is null and exists(select 1 from e where e.u=paths.u and e.i=paths.i and b='cart' and t<v)"
    )
)

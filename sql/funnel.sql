CREATE TABLE e AS SELECT DISTINCT u,i,c,b,t FROM raw WHERE u<>(SELECT u FROM raw ORDER BY rowid DESC LIMIT 1)
 AND t>=1511539200 AND t<1512316800 AND b IN ('pv','cart','buy','fav');
CREATE INDEX ix ON e(u,i,t);
CREATE TABLE paths AS
WITH first_view AS (
 SELECT u,i,c,t v FROM (
 SELECT *,row_number() over(partition by u,i order by t,c) rn FROM e WHERE b='pv'
 ) WHERE rn=1 AND t<1512230400
), steps AS (
 SELECT f.*,min(case when b='cart' then t end) a,min(case when b='buy' then t end) bought,
 min(case when b='fav' then t end) fav
 FROM first_view f LEFT JOIN e USING(u,i)
 WHERE t between v+1 and v+86400 GROUP BY u,i
), all_views AS (
 SELECT f.*,s.a,s.bought,s.fav FROM first_view f LEFT JOIN steps s USING(u,i)
)
SELECT f.*,min(t) paid FROM all_views f LEFT JOIN e ON e.u=f.u AND e.i=f.i AND e.b='buy'
 AND e.t>f.a AND e.t<=v+86400 GROUP BY f.u,f.i;
WITH daily AS (SELECT date(v,'unixepoch','+8 hours') d,count(*) views,count(a) carts,count(paid) conversions FROM paths GROUP BY 1)
SELECT *,round(100.0*conversions/nullif(carts,0),2) rate,views-lag(views) over(order by d) delta FROM daily;
CREATE INDEX iu ON e(u,t);
CREATE TABLE risk AS
WITH firstcart AS (SELECT u,i,min(t) a FROM e WHERE b='cart' GROUP BY u,i HAVING min(t)<1512230400)
SELECT f.u,f.i,a,cast((a+28800)%86400/3600 as int) hour,
sum(case when t<a and b='pv' then 1 else 0 end) pv,
sum(case when t<a and b='buy' then 1 else 0 end) prior_buy,
sum(case when t<a and e.i=f.i then 1 else 0 end) same_item,
1-max(case when t>a and e.i=f.i and b='buy' then 1 else 0 end) abandoned
FROM firstcart f JOIN e ON e.u=f.u and t between a-86400 and a+86400 GROUP BY f.u,f.i;

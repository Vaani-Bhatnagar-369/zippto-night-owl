-- Q1 Delivered orders after cleaning
SELECT count(*) AS orders FROM orders;
-- Q2 Net GMV by city since launch
SELECT city, round(sum(gmv-refund),0) AS net_gmv FROM orders WHERE post GROUP BY 1 ORDER BY 2 DESC;
-- Q3 Night share since launch (%)
SELECT round(100*avg(night::INT),2) AS night_pct FROM orders WHERE post;
-- Q4 AOV night vs day
SELECT night, round(avg(gmv),2) AS aov FROM orders WHERE post GROUP BY 1 ORDER BY 1 DESC;
-- Q5 On-time % night vs day
SELECT night, round(100*avg(ontime::INT),2) AS ontime_pct FROM orders WHERE post GROUP BY 1 ORDER BY 1 DESC;
-- Q6 Contribution margin per order (all store-nights charged)
SELECT night, round((sum(net_revenue-rider_cost-7) - CASE WHEN night THEN 2300*
  (SELECT count(*) FROM stores WHERE night_enabled) * (date_diff('day',DATE '2026-09-28',(SELECT max(ts)::DATE FROM orders))+1)
  ELSE 0 END)/count(*),2) AS cm_per_order FROM orders WHERE post GROUP BY night ORDER BY 1 DESC;
-- Q7 Night CM per order by city, worst first
SELECT city, round(avg(cm),2) AS cm_per_night_order FROM orders WHERE post AND night GROUP BY 1 ORDER BY 2;
-- Q8 Night repeat rate (%)
SELECT round(100*avg((n>=2)::INT),2) AS repeat_pct FROM (SELECT customer_id,count(*) n FROM orders WHERE post AND night GROUP BY 1);
-- Q9 Refund rate (%)
SELECT night, round(100*sum(refund)/sum(gmv),2) AS refund_pct FROM orders WHERE post GROUP BY 1 ORDER BY 1 DESC;
-- Q10 Duplicate rows removed
SELECT (SELECT count(*) FROM raw)-(SELECT count(*) FROM dedup) AS duplicates;
-- Q11 Raw rows stamped in UTC
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';
-- Q12 Night orders per assigned user and lift
WITH a AS (SELECT e.experiment_group g, count(DISTINCT e.customer_id) users, count(o.order_id) n
  FROM exp e LEFT JOIN orders o ON o.customer_id=e.customer_id AND o.night AND o.post GROUP BY 1)
SELECT g, users, n, round(n*1.0/users,4) AS per_user,
  round(100*((n*1.0/users)/(SELECT n*1.0/users FROM a WHERE g='control')-1),2) AS lift_pct FROM a ORDER BY 1 DESC;

CREATE TABLE raw AS SELECT * FROM read_csv('raw/orders.csv', types={'created_at':'VARCHAR'});
CREATE TABLE stores AS SELECT * FROM 'raw/stores.csv';
CREATE TABLE exp AS SELECT * FROM 'raw/experiment_assignment.csv';
CREATE TABLE rider AS SELECT * FROM 'raw/cost_rider_by_hour.csv';
-- UTC ('...Z') -> IST (+5:30), fix city spellings
CREATE TABLE std AS SELECT * EXCLUDE (created_at, city),
  CASE lower(trim(city)) WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai'
    WHEN 'bengaluru' THEN 'Bengaluru' WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru'
    WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram' ELSE 'Hyderabad' END AS city,
  replace(replace(created_at,'T',' '),'Z','')::TIMESTAMP
    + CASE WHEN created_at LIKE '%Z' THEN INTERVAL 330 MINUTE ELSE INTERVAL 0 MINUTE END AS ts
FROM raw;
CREATE TABLE dedup AS SELECT DISTINCT * EXCLUDE (source_system) FROM std;
CREATE TABLE real AS SELECT * FROM dedup WHERE NOT is_test;
-- delivered orders, with refund rows folded into their parent order
CREATE TABLE orders AS
WITH r AS (SELECT replace(order_id,'-R','') AS order_id, -sum(gmv) AS refund FROM real WHERE status='REFUNDED' GROUP BY 1),
b AS (SELECT o.*, coalesce(r.refund,0) AS refund, hour(ts) AS hour, hour(ts)<4 AS night,
        ts>=TIMESTAMP '2026-09-28' AS post, date_diff('day',DATE '2026-08-03',ts::DATE)//7+1 AS week
      FROM real o LEFT JOIN r USING(order_id) WHERE status='DELIVERED')
SELECT b.*, e.experiment_group AS grp,
  0.22*(gmv-discount)+delivery_fee AS net_revenue, rider_cost_per_order AS rider_cost,
  CASE WHEN night AND post THEN 2300.0/count(*) OVER (PARTITION BY store_id, ts::DATE, night) ELSE 0 END AS store_cost,
  delivered_minutes<=promised_minutes AS ontime
FROM b JOIN rider USING(hour) LEFT JOIN exp e USING(customer_id);
ALTER TABLE orders ADD COLUMN cm DOUBLE;
UPDATE orders SET cm = net_revenue-rider_cost-7-store_cost;

-- Q1 Cleaned delivered orders
SELECT COUNT(*) FROM orders
WHERE status='DELIVERED' AND is_test=0;

-- Q2 Night share since 28 Sep
SELECT COUNT(*) AS night_orders,
COUNT(*)*100.0/(SELECT COUNT(*) FROM orders WHERE status='DELIVERED') AS night_share
FROM orders
WHERE status='DELIVERED' AND EXTRACT(HOUR FROM created_at) BETWEEN 0 AND 3;

-- Q3 Night orders by city
SELECT city, COUNT(*) AS orders FROM orders
WHERE status='DELIVERED' AND EXTRACT(HOUR FROM created_at) BETWEEN 0 AND 3
GROUP BY city ORDER BY orders DESC;

-- Q4 AOV by night hour
SELECT EXTRACT(HOUR FROM created_at) AS hour, COUNT(*), AVG(gmv) AS aov
FROM orders WHERE status='DELIVERED'
GROUP BY hour ORDER BY hour;

-- Q8 On-time %
SELECT CASE WHEN EXTRACT(HOUR FROM created_at) BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END AS period,
AVG(CASE WHEN delivered_minutes<=promised_minutes THEN 1 ELSE 0 END)*100 AS ontime_pct
FROM orders WHERE status='DELIVERED' GROUP BY period;

-- Q9 Repeat night customers
SELECT customer_id, COUNT(*) AS cnt FROM orders
WHERE status='DELIVERED' AND EXTRACT(HOUR FROM created_at) BETWEEN 0 AND 3
GROUP BY customer_id HAVING COUNT(*)>=2;

-- Q12 Experiment
SELECT e.experiment_group, COUNT(*) AS orders, AVG(o.gmv) AS aov
FROM orders o JOIN experiment_assignment e ON o.customer_id=e.customer_id
WHERE o.status='DELIVERED' AND EXTRACT(HOUR FROM o.created_at) BETWEEN 0 AND 3
GROUP BY e.experiment_group;
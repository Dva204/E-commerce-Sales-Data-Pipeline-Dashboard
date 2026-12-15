-- 02_analysis.sql
-- Các truy vấn phân tích dữ liệu bán hàng E-commerce

-- Q1: Doanh thu theo tháng và tăng trưởng so với tháng trước (CTE, window function LAG)
WITH monthly AS (
    SELECT date_trunc('month', purchase_date)::date AS month,
           SUM(price) AS revenue,
           COUNT(DISTINCT order_id) AS orders
    FROM fact_order_items
    WHERE order_status = 'delivered'
    GROUP BY 1
)
SELECT month,
       ROUND(revenue::numeric, 2) AS revenue,
       orders,
       ROUND(
           (100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
            / NULLIF(LAG(revenue) OVER (ORDER BY month), 0))::numeric,
           1
       ) AS mom_growth_pct
FROM monthly
ORDER BY month;


-- Q2: Doanh thu lũy kế (SUM OVER)
WITH monthly AS (
    SELECT date_trunc('month', purchase_date)::date AS month,
           SUM(price) AS revenue
    FROM fact_order_items
    WHERE order_status = 'delivered'
    GROUP BY 1
)
SELECT month,
       ROUND(revenue::numeric, 2) AS revenue,
       ROUND((SUM(revenue) OVER (ORDER BY month))::numeric, 2) AS cumulative_revenue
FROM monthly
ORDER BY month;


-- Q3: Top 5 danh mục theo doanh thu từng năm (RANK với PARTITION BY)
WITH cat AS (
    SELECT EXTRACT(YEAR FROM f.purchase_date)::int AS year,
           p.category_vi,
           SUM(f.price) AS revenue
    FROM fact_order_items f
    JOIN dim_product p USING (product_id)
    WHERE f.order_status = 'delivered'
    GROUP BY 1, 2
), ranked AS (
    SELECT year,
           category_vi,
           ROUND(revenue::numeric, 2) AS revenue,
           RANK() OVER (PARTITION BY year ORDER BY revenue DESC) AS rnk
    FROM cat
)
SELECT *
FROM ranked
WHERE rnk <= 5
ORDER BY year, rnk;


-- Q4: Tỷ lệ giao trễ theo bang (FILTER, HAVING)
SELECT c.state,
       COUNT(DISTINCT f.order_id) AS orders,
       ROUND(
           100.0 * COUNT(DISTINCT f.order_id) FILTER (WHERE f.is_late)
           / COUNT(DISTINCT f.order_id),
           1
       ) AS late_pct
FROM fact_order_items f
JOIN dim_customer c USING (customer_id)
WHERE f.order_status = 'delivered'
  AND f.delivered_date IS NOT NULL
GROUP BY c.state
HAVING COUNT(DISTINCT f.order_id) >= 100
ORDER BY late_pct DESC;


-- Q5: Tỷ lệ khách mua lại (dùng customer_unique_id)
WITH per_customer AS (
    SELECT c.customer_unique_id,
           COUNT(DISTINCT f.order_id) AS n_orders
    FROM fact_order_items f
    JOIN dim_customer c USING (customer_id)
    WHERE f.order_status = 'delivered'
    GROUP BY 1
)
SELECT COUNT(*) AS customers,
       COUNT(*) FILTER (WHERE n_orders > 1) AS repeat_customers,
       ROUND(100.0 * COUNT(*) FILTER (WHERE n_orders > 1) / COUNT(*), 2) AS repeat_pct
FROM per_customer;


-- Q6: Phân nhóm khách hàng theo Recency & Monetary (NTILE) — Top 20 khách hàng giá trị nhất
WITH base AS (
    SELECT c.customer_unique_id,
           MAX(f.purchase_date) AS last_purchase,
           COUNT(DISTINCT f.order_id) AS frequency,
           SUM(f.price) AS monetary
    FROM fact_order_items f
    JOIN dim_customer c USING (customer_id)
    WHERE f.order_status = 'delivered'
    GROUP BY 1
), ref AS (
    SELECT MAX(purchase_date) AS today FROM fact_order_items
), scored AS (
    SELECT b.customer_unique_id,
           (r.today - b.last_purchase) AS recency_days,
           b.frequency,
           ROUND(b.monetary::numeric, 2) AS monetary,
           NTILE(5) OVER (ORDER BY (r.today - b.last_purchase) DESC) AS r_score,
           NTILE(5) OVER (ORDER BY b.monetary) AS m_score
    FROM base b
    CROSS JOIN ref r
)
SELECT *
FROM scored
ORDER BY r_score DESC, m_score DESC, monetary DESC
LIMIT 20;


-- Q7: Điểm đánh giá khi giao trễ và đúng hạn (JOIN fact)
WITH o AS (
    SELECT DISTINCT order_id, is_late
    FROM fact_order_items
    WHERE order_status = 'delivered'
      AND delivered_date IS NOT NULL
)
SELECT o.is_late,
       COUNT(*) AS orders,
       ROUND(AVG(r.review_score), 2) AS avg_review_score
FROM o
JOIN fact_reviews r USING (order_id)
GROUP BY o.is_late
ORDER BY o.is_late;


-- Q8: Tỷ trọng hình thức thanh toán
SELECT payment_type_vi,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(payment_value)::numeric, 2) AS total_value,
       ROUND((100.0 * SUM(payment_value) / SUM(SUM(payment_value)) OVER ())::numeric, 1) AS pct_of_total
FROM fact_payments
GROUP BY payment_type_vi
ORDER BY total_value DESC;

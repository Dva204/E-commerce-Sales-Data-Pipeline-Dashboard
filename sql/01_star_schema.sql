-- Xóa bảng cũ để chạy lại pipeline nhiều lần không lỗi
DROP TABLE IF EXISTS fact_order_items, fact_reviews, fact_payments,
                     dim_customer, dim_product, dim_seller, dim_date CASCADE;

-- ===== DIMENSIONS =====
CREATE TABLE dim_customer AS
SELECT customer_id,
       customer_unique_id,
       customer_city  AS city,
       customer_state AS state
FROM stg_customers;
ALTER TABLE dim_customer ADD PRIMARY KEY (customer_id);

CREATE TABLE dim_product AS
SELECT product_id,
       category_en,
       category_vi,
       product_weight_g AS weight_g,
       product_photos_qty AS photos_qty
FROM stg_products;
ALTER TABLE dim_product ADD PRIMARY KEY (product_id);

CREATE TABLE dim_seller AS
SELECT seller_id,
       seller_city  AS city,
       seller_state AS state
FROM stg_sellers;
ALTER TABLE dim_seller ADD PRIMARY KEY (seller_id);

CREATE TABLE dim_date AS
SELECT d::date                       AS date_id,
       EXTRACT(YEAR  FROM d)::int    AS year,
       EXTRACT(MONTH FROM d)::int    AS month,
       TO_CHAR(d, 'YYYY-MM')         AS year_month,
       EXTRACT(ISODOW FROM d)::int   AS day_of_week
FROM generate_series('2016-01-01'::date, '2018-12-31'::date, '1 day') AS d;
ALTER TABLE dim_date ADD PRIMARY KEY (date_id);

-- ===== FACTS =====
-- Grain: mỗi dòng là một món hàng trong một đơn
CREATE TABLE fact_order_items AS
SELECT i.order_id,
       i.order_item_id,
       i.product_id,
       i.seller_id,
       o.customer_id,
       o.order_status,
       o.order_status_vi,
       o.order_purchase_timestamp::date        AS purchase_date,
       o.order_delivered_customer_date::date   AS delivered_date,
       o.order_estimated_delivery_date::date   AS estimated_date,
       i.price,
       i.freight_value,
       (o.order_delivered_customer_date::date
          - o.order_purchase_timestamp::date)  AS delivery_days,
       (o.order_delivered_customer_date::date
          > o.order_estimated_delivery_date::date) AS is_late
FROM stg_order_items i
JOIN stg_orders o ON o.order_id = i.order_id;
ALTER TABLE fact_order_items ADD PRIMARY KEY (order_id, order_item_id);

-- Mỗi đơn có thể có nhiều đánh giá: giữ đánh giá mới nhất
CREATE TABLE fact_reviews AS
SELECT DISTINCT ON (order_id)
       order_id, review_score, review_creation_date::date AS review_date
FROM stg_reviews
ORDER BY order_id, review_creation_date DESC, review_answer_timestamp DESC;
ALTER TABLE fact_reviews ADD PRIMARY KEY (order_id);

CREATE TABLE fact_payments AS
SELECT order_id, payment_sequential, payment_type, payment_type_vi,
       payment_installments, payment_value
FROM stg_payments;
ALTER TABLE fact_payments ADD PRIMARY KEY (order_id, payment_sequential);

CREATE INDEX idx_fact_purchase_date ON fact_order_items (purchase_date);
CREATE INDEX idx_fact_customer      ON fact_order_items (customer_id);
CREATE INDEX idx_fact_product       ON fact_order_items (product_id);
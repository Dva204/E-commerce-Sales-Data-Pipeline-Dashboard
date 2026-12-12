# Ghi chú khám phá dữ liệu (`explore.py`)

## Tóm tắt nhanh các bảng dữ liệu thô (`data/raw/`)

| File CSV | Số dòng | Số cột | Cột bị thiếu dữ liệu (NULL) | Dòng trùng hoàn toàn |
|---|---:|---:|---|---:|
| `olist_customers_dataset.csv` | 99,441 | 5 | Không có | 0 |
| `olist_geolocation_dataset.csv` | 1,000,163 | 5 | Không có | **261,831** |
| `olist_order_items_dataset.csv` | 112,650 | 7 | Không có | 0 |
| `olist_order_payments_dataset.csv` | 103,886 | 5 | Không có | 0 |
| `olist_order_reviews_dataset.csv` | 99,224 | 7 | `review_comment_title` (87,656), `review_comment_message` (58,247) | 0 |
| `olist_orders_dataset.csv` | 99,441 | 8 | `order_approved_at` (160), `order_delivered_carrier_date` (1,783), `order_delivered_customer_date` (2,965) | 0 |
| `olist_products_dataset.csv` | 32,951 | 9 | `product_category_name`, `product_name_lenght`, `product_description_lenght`, `product_photos_qty` (610); `product_weight_g`, `product_length_cm`, `product_height_cm`, `product_width_cm` (2) | 0 |
| `olist_sellers_dataset.csv` | 3,095 | 4 | Không có | 0 |
| `product_category_name_translation.csv` | 71 | 2 | Không có | 0 |

## Lưu ý cho bước làm sạch (ETL)
- **`olist_geolocation_dataset.csv`**: có **261,831** dòng trùng hoàn toàn → cần `drop_duplicates()` (hoặc gom theo `zip_code_prefix` lấy trung bình `lat`/`lng`).
- **`olist_orders_dataset.csv`**: thiếu các mốc thời gian giao hàng chủ yếu ở các đơn chưa giao / bị hủy (`canceled`, `unavailable`, `shipped`...) → giữ nguyên `NULL` hợp lệ, nhưng cần kiểm tra logic theo `order_status`.
- **`olist_products_dataset.csv`**: có 610 sản phẩm thiếu `product_category_name` → gán `"Chưa phân loại"` khi map tiếng Việt; chú ý 2 lỗi chính tả tên cột gốc (`product_name_lenght`, `product_description_lenght`).
- **`olist_order_reviews_dataset.csv`**: khách hàng chỉ chấm sao mà không để lại bình luận nên `review_comment_title` và `review_comment_message` bị `NULL` nhiều là bình thường.

## Kết quả chạy gốc (`explore.py`)

```text
======================================================================
olist_customers_dataset.csv (99441, 5)
Cột có giá trị thiếu:
Series([], dtype: int64)
Số dòng trùng hoàn toàn: 0
======================================================================
olist_geolocation_dataset.csv (1000163, 5)
Cột có giá trị thiếu:
Series([], dtype: int64)
Số dòng trùng hoàn toàn: 261831
======================================================================
olist_order_items_dataset.csv (112650, 7)
Cột có giá trị thiếu:
Series([], dtype: int64)
Số dòng trùng hoàn toàn: 0
======================================================================
olist_order_payments_dataset.csv (103886, 5)
Cột có giá trị thiếu:
Series([], dtype: int64)
Số dòng trùng hoàn toàn: 0
======================================================================
olist_order_reviews_dataset.csv (99224, 7)
Cột có giá trị thiếu:
review_comment_title      87656
review_comment_message    58247
dtype: int64
Số dòng trùng hoàn toàn: 0
======================================================================
olist_orders_dataset.csv (99441, 8)
Cột có giá trị thiếu:
order_approved_at                 160
order_delivered_carrier_date     1783
order_delivered_customer_date    2965
dtype: int64
Số dòng trùng hoàn toàn: 0
======================================================================
olist_products_dataset.csv (32951, 9)
Cột có giá trị thiếu:
product_category_name         610
product_name_lenght           610
product_description_lenght    610
product_photos_qty            610
product_weight_g                2
product_length_cm               2
product_height_cm               2
product_width_cm                2
dtype: int64
Số dòng trùng hoàn toàn: 0
======================================================================
olist_sellers_dataset.csv (3095, 4)
Cột có giá trị thiếu:
Series([], dtype: int64)
Số dòng trùng hoàn toàn: 0
======================================================================
product_category_name_translation.csv (71, 2)
Cột có giá trị thiếu:
Series([], dtype: int64)
Số dòng trùng hoàn toàn: 0
```


# Olist E-commerce Sales Data Pipeline & Dashboard

## Cấu trúc thư mục

```text
olist-data-pipeline/
├── data/
│   └── raw/                 # CSV tải về (KHÔNG commit)
├── etl/
│   ├── pipeline.py          # Đọc, làm sạch, nạp vào staging
│   └── checks.py            # Kiểm tra chất lượng dữ liệu
├── sql/
│   ├── 01_star_schema.sql   # Tạo Star Schema
│   └── 02_analysis.sql      # Truy vấn phân tích
├── dashboard/
│   └── app.py               # Ứng dụng Dashboard
├── docker-compose.yml
├── requirements.txt
├── .gitignore
└── README.md
```


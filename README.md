# Olist E-commerce Sales Data Pipeline & Dashboard

## Kiến trúc dữ liệu (Star Schema)

![Olist Star Schema](docs/star_schema.svg)

## Cấu trúc thư mục

```text
olist-data-pipeline/
├── data/
│   └── raw/                 # CSV tải về (KHÔNG commit)
├── docs/
│   └── star_schema.svg      # Sơ đồ Star Schema
├── etl/
│   ├── pipeline.py          # Đọc, làm sạch, nạp vào staging
│   ├── translations.py      # Mapping dịch tiếng Việt (danh mục, trạng thái, thanh toán)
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


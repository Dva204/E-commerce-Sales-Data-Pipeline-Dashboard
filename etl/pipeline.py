"""ETL: đọc CSV Olist, làm sạch, nạp vào PostgreSQL (staging) và dựng star schema."""
import logging
import os
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from etl.translations import (
    translate_order_status,
    translate_payment_type,
    translate_product_category,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("pipeline")

RAW = ROOT / "data" / "raw"
SQL_DIR = ROOT / "sql"
DB_URL = os.getenv(
    "DATABASE_URL", "postgresql+psycopg2://olist:olist@localhost:5432/olist"
)

FILES = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}


# ---------- EXTRACT ----------
def extract() -> dict[str, pd.DataFrame]:
    data = {}
    for name, filename in FILES.items():
        df = pd.read_csv(RAW / filename)
        log.info("Đọc %-22s %7d dòng", name, len(df))
        data[name] = df
    return data


# ---------- TRANSFORM ----------
def transform(data: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    orders = data["orders"].drop_duplicates(subset="order_id").copy()
    for col in [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]:
        orders[col] = pd.to_datetime(orders[col], errors="coerce")
    orders["order_status_vi"] = translate_order_status(orders["order_status"])

    items = data["order_items"].drop_duplicates(subset=["order_id", "order_item_id"]).copy()
    items["shipping_limit_date"] = pd.to_datetime(items["shipping_limit_date"], errors="coerce")
    for col in ["price", "freight_value"]:
        items[col] = pd.to_numeric(items[col], errors="coerce")

    customers = data["customers"].drop_duplicates(subset="customer_id").copy()
    customers["customer_city"] = customers["customer_city"].str.strip().str.title()

    # Cột gốc bị viết sai chính tả (lenght): đổi lại cho đúng
    products = data["products"].drop_duplicates(subset="product_id").rename(
        columns={
            "product_name_lenght": "product_name_length",
            "product_description_lenght": "product_description_length",
        }
    )
    # Gắn tên danh mục tiếng Anh và tiếng Việt
    products = products.merge(data["category_translation"], on="product_category_name", how="left")
    products["category_en"] = products["product_category_name_english"].fillna("unknown")
    products["category_vi"] = translate_product_category(products["product_category_name"])
    products = products.drop(columns=["product_category_name_english"])

    sellers = data["sellers"].drop_duplicates(subset="seller_id").copy()
    sellers["seller_city"] = sellers["seller_city"].str.strip().str.title()

    payments = data["payments"].drop_duplicates(subset=["order_id", "payment_sequential"]).copy()
    payments["payment_type_vi"] = translate_payment_type(payments["payment_type"])

    reviews = data["reviews"].drop_duplicates(subset="review_id").copy()
    for col in ["review_creation_date", "review_answer_timestamp"]:
        reviews[col] = pd.to_datetime(reviews[col], errors="coerce")

    return {
        "orders": orders,
        "order_items": items,
        "customers": customers,
        "products": products,
        "sellers": sellers,
        "payments": payments,
        "reviews": reviews,
    }


# ---------- LOAD ----------
def load_staging(engine, tables: dict[str, pd.DataFrame]) -> None:
    for name, df in tables.items():
        df.to_sql(
            f"stg_{name}",
            engine,
            if_exists="replace",
            index=False,
            method="multi",
            chunksize=5_000,
        )
        log.info("Nạp stg_%-14s %7d dòng", name, len(df))


def run_sql_file(engine, path: Path) -> None:
    sql = path.read_text(encoding="utf-8")
    with engine.begin() as conn:
        conn.exec_driver_sql(sql)
    log.info("Đã chạy %s", path.name)


def main() -> None:
    engine = create_engine(DB_URL)
    tables = transform(extract())
    load_staging(engine, tables)
    run_sql_file(engine, SQL_DIR / "01_star_schema.sql")
    log.info("Pipeline hoàn tất")


if __name__ == "__main__":
    main()
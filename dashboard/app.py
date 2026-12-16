"""Dashboard hiển thị dữ liệu phân tích bán hàng Olist."""

import os
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text

DB_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://olist:olist@localhost:5432/olist",
)

st.set_page_config(page_title="Olist Sales Dashboard", layout="wide")

@st.cache_resource
def get_engine():
    return create_engine(DB_URL)

@st.cache_data(ttl=600)
def query(sql: str, params: dict | None = None) -> pd.DataFrame:
    with get_engine().connect() as conn:
        return pd.read_sql(text(sql), conn, params=params or {})

st.title("Olist E-Commerce Sales Dashboard")

# Bộ lọc
states = query("SELECT DISTINCT state FROM dim_customer ORDER BY 1")["state"].tolist()
cats = query("SELECT DISTINCT category_vi FROM dim_product ORDER BY 1")["category_vi"].tolist()

st.sidebar.header("Bộ lọc")
date_range = st.sidebar.date_input(
    "Khoảng thời gian", value=(date(2017, 1, 1), date(2018, 8, 31))
)
sel_states = st.sidebar.multiselect("Bang", states, default=states)
sel_cats = st.sidebar.multiselect("Danh mục", cats, default=cats)

if len(date_range) != 2 or not sel_states or not sel_cats:
    st.info("Hãy chọn đủ khoảng thời gian (từ ngày - đến ngày), ít nhất một bang và một danh mục")
    st.stop()

df = query(
    """
    SELECT f.order_id, f.purchase_date, f.price, f.is_late,
           p.category_vi, c.state, c.customer_unique_id
    FROM fact_order_items f
    JOIN dim_product p USING (product_id)
    JOIN dim_customer c USING (customer_id)
    WHERE f.order_status = 'delivered'
      AND f.purchase_date BETWEEN :d1 AND :d2
      AND p.category_vi = ANY(:cats)
      AND c.state = ANY(:states)
    """,
    params={"d1": date_range[0], "d2": date_range[1], "cats": sel_cats, "states": sel_states},
)

if df.empty:
    st.warning("Không có dữ liệu cho bộ lọc này")
    st.stop()

#Chỉ số chính
revenue = df['price'].sum()
orders = df['order_id'].nunique()
late_pct = df.drop_duplicates("order_id")["is_late"].astype(float).mean() * 100
customers = df["customer_unique_id"].nunique()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Doanh thu", f"{revenue:,.0f}")
c2.metric("Số đơn", f"{orders:,}")
c3.metric("Giá trị đơn trung bình", f"{revenue / orders:,.1f}")
c4.metric("Tỷ lệ giao trễ", f"{late_pct:.1f}%")

# Biểu đồ
df["month"] = pd.to_datetime(df["purchase_date"]).dt.to_period("M").dt.to_timestamp()
monthly = df.groupby("month", as_index=False)["price"].sum()
st.plotly_chart(px.line(monthly, x="month", y="price", title="Doanh thu theo tháng"),
                use_container_width=True)

left, right = st.columns(2)
top_cat = (df.groupby("category_vi", as_index=False)["price"].sum()
             .nlargest(10, "price").sort_values("price"))
left.plotly_chart(px.bar(top_cat, x="price", y="category_vi", orientation="h",
                         title="Top 10 danh mục theo doanh thu"), use_container_width=True)

by_state = (df.drop_duplicates("order_id").groupby("state")
              .agg(orders=("order_id", "count"), late=("is_late", lambda s: s.astype(float).mean() * 100))
              .reset_index())
by_state = by_state[by_state["orders"] >= 100].sort_values("late", ascending=False)
right.plotly_chart(px.bar(by_state, x="state", y="late",
                          title="Tỉ lệ giao trễ theo bang (bang từ 100 đơn)"),
                   use_container_width=True)
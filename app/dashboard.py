"""Stage 1 dashboard. Run: streamlit run app/dashboard.py"""
import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine

DB_URL = "postgresql+psycopg2://retail:retail@127.0.0.1:5433/retail"
st.set_page_config(page_title="Expiry Assistant", layout="wide")

@st.cache_data(ttl=60)
def query(sql: str) -> pd.DataFrame:
    return pd.read_sql(sql, create_engine(DB_URL))

stores = query("SELECT * FROM stores")
store_name = st.sidebar.selectbox("Store", stores.store_name)
store_id = int(stores.loc[stores.store_name == store_name, "store_id"].iloc[0])
horizon = st.sidebar.slider("Expiring within (days)", 1, 7, 3)

stock = query(f"""
    SELECT b.*, p.product_name, p.category, p.unit_cost, p.unit_price,
           (b.expiry_date::date - CURRENT_DATE) AS days_left
    FROM stock_batches b JOIN products p USING (product_id)
    WHERE b.store_id = {store_id}
""")
stock["stock_value"] = stock.quantity_on_hand * stock.unit_cost
expiring = stock[stock.days_left <= horizon].sort_values("days_left")

st.title(f"Expiry Assistant - {store_name}")
c1, c2, c3 = st.columns(3)
c1.metric("Units on hand", f"{stock.quantity_on_hand.sum():,}")
c2.metric(f"Batches expiring in {horizon}d", len(expiring))
c3.metric("Cost value at risk", f"{expiring.stock_value.sum():,.0f}")

st.subheader("Items expiring soon")
st.dataframe(expiring[["product_name", "category", "quantity_on_hand",
                       "days_left", "stock_value"]], use_container_width=True)

sales = query(f"""
    SELECT s.sale_date, p.category, s.units_sold
    FROM sales s JOIN products p USING (product_id)
    WHERE s.store_id = {store_id} AND s.sale_date >= CURRENT_DATE - 30
""")
daily = sales.groupby(["sale_date", "category"], as_index=False).units_sold.sum()
st.subheader("Daily sales, last 30 days")
st.plotly_chart(px.line(daily, x="sale_date", y="units_sold", color="category"),
                use_container_width=True)

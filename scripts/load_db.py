"""Loads the CSV files into PostgreSQL."""
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine

DB_URL = "postgresql+psycopg2://retail:retail@127.0.0.1:5433/retail"
DATA = Path(__file__).resolve().parent.parent / "data"
engine = create_engine(DB_URL)

for table, dates in {
    "stores": [], "products": [],
    "sales": ["sale_date"],
    "stock_batches": ["received_date", "expiry_date"],
}.items():
    df = pd.read_csv(DATA / f"{table}.csv", parse_dates=dates)
    df.to_sql(table, engine, if_exists="replace", index=False)
    print(f"loaded {table}: {len(df)} rows")

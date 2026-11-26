"""Creates synthetic retail data as CSV files in /data."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
OUT = Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)
TODAY = pd.Timestamp.today().normalize()
HISTORY_DAYS = 90

# category -> (product names, shelf-life range in days, price range)
CATALOG = {
    "Dairy": (["Milk 1L", "Yoghurt 500g", "Cheddar 200g", "Butter 250g",
               "Double Cream", "Cottage Cheese", "Eggs x6"], (5, 14), (1.0, 4.0)),
    "Bakery": (["White Loaf", "Wholemeal Loaf", "Croissant x4", "Bagels x4",
                "Sourdough"], (2, 4), (1.0, 3.5)),
    "Produce": (["Bananas", "Apples", "Spinach", "Tomatoes", "Strawberries",
                 "Avocados", "Carrots"], (3, 10), (0.8, 3.0)),
    "Meat": (["Chicken Breast", "Beef Mince", "Pork Sausages", "Bacon"],
             (3, 7), (3.0, 8.0)),
    "Ready Meals": (["Lasagne", "Chicken Curry", "Veg Pasta"], (4, 8), (3.0, 6.0)),
}
STORES = pd.DataFrame({
    "store_id": [1, 2, 3],
    "store_name": ["City Centre", "Suburb", "Retail Park"],
    "size_factor": [1.3, 0.8, 1.0],
})

# ---- products ----
rows, pid = [], 1
for category, (names, (lo, hi), (plo, phi)) in CATALOG.items():
    for name in names:
        price = round(float(rng.uniform(plo, phi)), 2)
        rows.append({
            "product_id": pid, "product_name": name, "category": category,
            "shelf_life_days": int(rng.integers(lo, hi + 1)),
            "unit_price": price,
            "unit_cost": round(price * float(rng.uniform(0.5, 0.7)), 2),
            "base_daily_demand": round(float(rng.uniform(5, 40)), 1),
        })
        pid += 1
products = pd.DataFrame(rows)

# ---- sales history (weekend uplift + noise) ----
sales = []
for d in range(HISTORY_DAYS, 0, -1):
    date = TODAY - pd.Timedelta(days=d)
    weekend = 1.3 if date.dayofweek >= 5 else 1.0
    for _, s in STORES.iterrows():
        for _, p in products.iterrows():
            lam = p.base_daily_demand * s.size_factor * weekend
            sales.append((date, s.store_id, p.product_id, int(rng.poisson(lam))))
sales = pd.DataFrame(sales, columns=["sale_date", "store_id", "product_id", "units_sold"])

# ---- current stock batches (some deliberately overstocked) ----
batches, bid = [], 1
for _, s in STORES.iterrows():
    for _, p in products.iterrows():
        for _ in range(int(rng.integers(1, 3))):
            age = int(rng.integers(0, p.shelf_life_days))
            received = TODAY - pd.Timedelta(days=age)
            expiry = received + pd.Timedelta(days=int(p.shelf_life_days))
            cover_days = rng.uniform(1, 9)  # more cover than shelf life left = waste risk
            qty = int(p.base_daily_demand * s.size_factor * cover_days)
            batches.append((bid, s.store_id, p.product_id, received, expiry, max(qty, 1)))
            bid += 1
batches = pd.DataFrame(batches, columns=[
    "batch_id", "store_id", "product_id", "received_date", "expiry_date", "quantity_on_hand"])

STORES.drop(columns="size_factor").to_csv(OUT / "stores.csv", index=False)
products.drop(columns="base_daily_demand").to_csv(OUT / "products.csv", index=False)
sales.to_csv(OUT / "sales.csv", index=False)
batches.to_csv(OUT / "stock_batches.csv", index=False)
print(f"products={len(products)} sales={len(sales)} batches={len(batches)} -> {OUT}")

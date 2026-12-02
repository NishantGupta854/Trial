"""
Generate the synthetic dataset for the Aurora Outfitters Power BI showcase.

Aurora Outfitters is a FICTIONAL outdoor-gear retailer. Every name, email and
number in this dataset is made up.

The output is a small star schema (3 years, ~55k order lines) written to /data:

    fact_sales.csv      one row per order line
    fact_returns.csv    one row per returned order line
    targets_wide.csv    monthly sales targets in a WIDE layout (Jan..Dec columns),
                        so Power Query has something to Unpivot
    dim_product.csv     product catalogue
    dim_customer.csv    customers (deliberately a little dirty, see below)
    dim_store.csv       retail + online stores with lat/long
    dim_salesrep.csv    sales reps with emails (used for dynamic row-level security)

Deliberate data quality issues (so the Power Query layer has real work to do):
    * dim_customer: inconsistent casing / extra spaces in Segment and City,
      plus ~40 exact duplicate rows
    * dim_product:  stray whitespace in some product names
    * fact_sales:   ~1% of DiscountPct values are blank
    * fact_returns: some ReturnReason values are blank

Usage:
    python scripts/generate_data.py            # writes to ./data
    python scripts/generate_data.py --out DIR  # writes somewhere else

The random seed is fixed, so the output is identical on every run.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
START = pd.Timestamp("2023-01-01")
END = pd.Timestamp("2025-12-31")
N_CUSTOMERS = 6000
N_ORDERS = 26000

rng = np.random.default_rng(SEED)

# --------------------------------------------------------------------------
# Geography
# --------------------------------------------------------------------------
# (city, country, region, latitude, longitude)
CITIES = [
    ("New York", "United States", "North America", 40.7128, -74.0060),
    ("Chicago", "United States", "North America", 41.8781, -87.6298),
    ("Los Angeles", "United States", "North America", 34.0522, -118.2437),
    ("Seattle", "United States", "North America", 47.6062, -122.3321),
    ("Denver", "United States", "North America", 39.7392, -104.9903),
    ("Toronto", "Canada", "North America", 43.6532, -79.3832),
    ("Vancouver", "Canada", "North America", 49.2827, -123.1207),
    ("London", "United Kingdom", "Europe", 51.5074, -0.1278),
    ("Manchester", "United Kingdom", "Europe", 53.4808, -2.2426),
    ("Berlin", "Germany", "Europe", 52.5200, 13.4050),
    ("Munich", "Germany", "Europe", 48.1351, 11.5820),
    ("Paris", "France", "Europe", 48.8566, 2.3522),
    ("Amsterdam", "Netherlands", "Europe", 52.3676, 4.9041),
    ("Stockholm", "Sweden", "Europe", 59.3293, 18.0686),
    ("Sydney", "Australia", "Asia Pacific", -33.8688, 151.2093),
    ("Melbourne", "Australia", "Asia Pacific", -37.8136, 144.9631),
    ("Singapore", "Singapore", "Asia Pacific", 1.3521, 103.8198),
    ("Tokyo", "Japan", "Asia Pacific", 35.6762, 139.6503),
    ("Mumbai", "India", "Asia Pacific", 19.0760, 72.8777),
    ("Bengaluru", "India", "Asia Pacific", 12.9716, 77.5946),
    ("São Paulo", "Brazil", "Latin America", -23.5505, -46.6333),
    ("Mexico City", "Mexico", "Latin America", 19.4326, -99.1332),
    ("Santiago", "Chile", "Latin America", -33.4489, -70.6693),
    ("Bogotá", "Colombia", "Latin America", 4.7110, -74.0721),
]
REGIONS = ["North America", "Europe", "Asia Pacific", "Latin America"]

# Retail store cities (a subset); every region also gets one online store.
RETAIL_CITIES = [
    "New York", "Chicago", "Seattle", "Denver", "Toronto",
    "London", "Berlin", "Paris", "Amsterdam",
    "Sydney", "Singapore", "Tokyo", "Bengaluru",
    "São Paulo", "Mexico City", "Santiago",
]

FIRST_NAMES = [
    "Aarav", "Maya", "Liam", "Sofia", "Noah", "Amara", "Ethan", "Yuki", "Lucas",
    "Priya", "Mateo", "Chloe", "Oliver", "Isabela", "Arjun", "Emma", "Kai",
    "Zara", "Leo", "Hana", "Daniel", "Freya", "Diego", "Aisha", "Samuel",
    "Mia", "Ravi", "Elena", "Tomás", "Grace", "Hiro", "Nora", "Felix", "Ana",
    "Jonas", "Leila", "Marco", "Ines", "Owen", "Sara",
]
LAST_NAMES = [
    "Sharma", "Nguyen", "Garcia", "Müller", "Smith", "Tanaka", "Silva", "Brown",
    "Kumar", "Rossi", "Johansson", "Martin", "Lopez", "Patel", "Dubois", "Kim",
    "Wilson", "Costa", "Fischer", "Okafor", "Reyes", "Novak", "Hughes", "Sato",
    "Mendes", "Clarke", "Iyer", "Bakker", "Moreau", "Chen",
]


# --------------------------------------------------------------------------
# Products
# --------------------------------------------------------------------------
# category -> subcategory -> (min price, max price, product noun, typical max qty)
CATALOGUE = {
    "Camping": {
        "Tents": (150, 600, "Tent", 1),
        "Sleeping Bags": (60, 250, "Sleeping Bag", 2),
        "Camp Kitchen": (20, 120, "Stove Kit", 3),
        "Lighting": (15, 80, "Headlamp", 4),
    },
    "Apparel": {
        "Jackets": (80, 350, "Jacket", 2),
        "Base Layers": (30, 90, "Base Layer", 4),
        "Footwear": (70, 220, "Hiking Boot", 2),
        "Accessories": (10, 50, "Beanie", 5),
    },
    "Climbing": {
        "Ropes": (120, 300, "Rope", 1),
        "Harnesses": (50, 150, "Harness", 2),
        "Carabiners": (8, 30, "Carabiner", 6),
    },
    "Cycling": {
        "Bikes": (600, 2500, "Bike", 1),
        "Helmets": (40, 200, "Helmet", 2),
        "Bike Parts": (15, 150, "Groupset", 3),
    },
    "Water Sports": {
        "Kayaks": (400, 1500, "Kayak", 1),
        "Paddles": (50, 200, "Paddle", 2),
        "Life Vests": (40, 120, "Life Vest", 2),
    },
}
BRANDS = ["Northpeak", "TrailForge", "BlueRidge Co", "Summit & Co", "Wildbound", "Aurora Gear"]
ADJECTIVES = ["Alpine", "Ridge", "Trail", "Glacier", "Canyon", "Summit", "Storm",
              "Basecamp", "Horizon", "Tundra", "Cascade", "Ember"]
MODELS = ["Lite", "Pro", "X", "2.0", "Max", "Elite", "Sport", "Classic"]
# Relative popularity of each category (drives the product mix)
CATEGORY_WEIGHT = {"Camping": 1.3, "Apparel": 1.8, "Climbing": 0.6, "Cycling": 0.7, "Water Sports": 0.5}


def build_products() -> pd.DataFrame:
    rows = []
    key = 1
    used_names: set[str] = set()
    for category, subs in CATALOGUE.items():
        for sub, (pmin, pmax, noun, max_qty) in subs.items():
            n = int(rng.integers(8, 13))
            for _ in range(n):
                brand = str(rng.choice(BRANDS))
                while True:
                    name = f"{brand} {rng.choice(ADJECTIVES)} {noun} {rng.choice(MODELS)}"
                    if name not in used_names:
                        used_names.add(name)
                        break
                list_price = round(float(rng.uniform(pmin, pmax)), 2)
                # House brand earns a better margin
                cost_ratio = rng.uniform(0.38, 0.50) if brand == "Aurora Gear" else rng.uniform(0.48, 0.66)
                launch = START - pd.Timedelta(days=int(rng.integers(0, 900)))
                if rng.random() < 0.12:  # a few launches during the period
                    launch = START + pd.Timedelta(days=int(rng.integers(30, 800)))
                rows.append({
                    "ProductKey": key,
                    "ProductName": name,
                    "Subcategory": sub,
                    "Category": category,
                    "Brand": brand,
                    "UnitCost": round(list_price * cost_ratio, 2),
                    "ListPrice": list_price,
                    "LaunchDate": launch.date(),
                    "_max_qty": max_qty,
                    # Zipf-ish popularity within a category, scaled by category demand
                    "_weight": CATEGORY_WEIGHT[category] * float(rng.pareto(1.6) + 0.3),
                })
                key += 1
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# Stores and sales reps
# --------------------------------------------------------------------------
def build_stores() -> pd.DataFrame:
    city_lookup = {c[0]: c for c in CITIES}
    rows = []
    key = 1
    for city in RETAIL_CITIES:
        _, country, region, lat, lon = city_lookup[city]
        rows.append({
            "StoreKey": key, "StoreName": f"Aurora {city}", "Channel": "Retail",
            "City": city, "Country": country, "Region": region,
            "Latitude": lat, "Longitude": lon,
            "OpenDate": (START - pd.Timedelta(days=int(rng.integers(200, 3000)))).date(),
            "SquareFeet": int(rng.integers(8, 30)) * 1000,
        })
        key += 1
    for region in REGIONS:
        rows.append({
            "StoreKey": key, "StoreName": f"Aurora Online - {region}", "Channel": "Online",
            "City": None, "Country": None, "Region": region,
            "Latitude": None, "Longitude": None,
            "OpenDate": pd.Timestamp("2019-01-01").date(), "SquareFeet": None,
        })
        key += 1
    df = pd.DataFrame(rows)
    df["SquareFeet"] = df["SquareFeet"].astype("Int64")
    return df


def build_salesreps() -> pd.DataFrame:
    rows = []
    key = 1
    used: set[str] = set()
    for region in REGIONS:
        manager = None
        for i in range(3):
            while True:
                first, last = str(rng.choice(FIRST_NAMES)), str(rng.choice(LAST_NAMES))
                if f"{first} {last}" not in used:
                    used.add(f"{first} {last}")
                    break
            name = f"{first} {last}"
            email_local = (
                f"{first}.{last}".lower()
                .replace("ü", "u").replace("á", "a").replace("ó", "o").replace("é", "e")
            )
            if i == 0:
                manager = name
            rows.append({
                "SalesRepKey": key,
                "SalesRepName": name,
                "Email": f"{email_local}@aurora-outfitters.example",
                "Region": region,
                "Title": "Regional Manager" if i == 0 else "Sales Representative",
                "ManagerName": None if i == 0 else manager,
            })
            key += 1
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# Customers
# --------------------------------------------------------------------------
def region_weights(t: float) -> np.ndarray:
    """Region mix for customers acquired at time t (0 = start, 1 = end).
    Asia Pacific grows fastest, North America share shrinks a bit."""
    w = np.array([0.42 - 0.08 * t, 0.30 - 0.02 * t, 0.17 + 0.08 * t, 0.11 + 0.02 * t])
    return w / w.sum()


def build_customers() -> pd.DataFrame:
    total_days = (END - START).days
    # More customers acquired later (business is growing); a chunk existed before 2023
    u = rng.random(N_CUSTOMERS)
    start_offset = np.where(u < 0.30, 0, (rng.random(N_CUSTOMERS) ** 0.85) * (total_days - 45)).astype(int)
    start_offset.sort()
    rows = []
    city_by_region = {r: [c for c in CITIES if c[2] == r] for r in REGIONS}
    for i in range(N_CUSTOMERS):
        t = start_offset[i] / total_days
        region = str(rng.choice(REGIONS, p=region_weights(t)))
        city = city_by_region[region][int(rng.integers(len(city_by_region[region])))]
        segment = str(rng.choice(["Consumer", "Small Business", "Corporate"], p=[0.65, 0.22, 0.13]))
        signup = START + pd.Timedelta(days=int(start_offset[i]))
        if start_offset[i] == 0:  # pre-existing customers signed up earlier
            signup = START - pd.Timedelta(days=int(rng.integers(1, 1100)))
        rows.append({
            "CustomerKey": i + 1,
            "CustomerName": f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}",
            "Segment": segment,
            "AgeGroup": str(rng.choice(["18-24", "25-34", "35-44", "45-54", "55-64", "65+"],
                                       p=[0.12, 0.28, 0.25, 0.17, 0.11, 0.07])),
            "LoyaltyTier": str(rng.choice(["Bronze", "Silver", "Gold", "Platinum"], p=[0.5, 0.3, 0.15, 0.05])),
            "City": city[0],
            "Country": city[1],
            "Region": region,
            "SignupDate": signup.date(),
            # helper columns (dropped before writing)
            "_start": START + pd.Timedelta(days=int(start_offset[i])),
            # how long the customer stays active (some churn quickly, some stay)
            "_end": START + pd.Timedelta(days=int(start_offset[i] + rng.exponential(700) + 30)),
            "_propensity": float(rng.gamma(1.2, 1.0)),
        })
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# Orders
# --------------------------------------------------------------------------
def daily_weights(dates: pd.DatetimeIndex) -> np.ndarray:
    t = (dates - START).days.to_numpy() / (END - START).days
    trend = 1.0 + 0.45 * t  # steady growth over three years
    month = dates.month.to_numpy()
    season = np.select(
        [month == 11, month == 12, np.isin(month, [6, 7, 8]), np.isin(month, [1, 2])],
        [1.45, 1.6, 1.25, 0.75], default=1.0,
    )
    weekday = np.where(dates.dayofweek.to_numpy() >= 5, 1.25, 1.0)
    black_friday = np.where((month == 11) & (dates.day.to_numpy() >= 22) & (dates.day.to_numpy() <= 30), 1.8, 1.0)
    noise = rng.normal(1.0, 0.08, len(dates)).clip(0.7, 1.3)
    w = trend * season * weekday * black_friday * noise
    return w / w.sum()


def discount_for(date: pd.Timestamp) -> float:
    in_promo = (date.month == 11 and 22 <= date.day <= 30) or (date.month == 7 and date.day <= 15)
    if in_promo:
        return float(rng.choice([0.15, 0.20, 0.25, 0.30], p=[0.3, 0.35, 0.25, 0.10]))
    return float(rng.choice([0.0, 0.05, 0.10, 0.15], p=[0.68, 0.17, 0.11, 0.04]))


def build_sales(products, customers, stores, reps):
    dates = pd.date_range(START, END, freq="D")
    order_dates = np.sort(rng.choice(dates, size=N_ORDERS, p=daily_weights(dates)))

    cust_start = customers["_start"].to_numpy()
    cust_end = customers["_end"].to_numpy()
    cust_prop = customers["_propensity"].to_numpy()
    cust_region = customers["Region"].to_numpy()

    stores_by_region = {
        r: (stores[(stores.Region == r) & (stores.Channel == "Retail")].StoreKey.tolist(),
            stores[(stores.Region == r) & (stores.Channel == "Online")].StoreKey.iloc[0])
        for r in REGIONS
    }
    reps_by_region = {r: reps[reps.Region == r].SalesRepKey.tolist() for r in REGIONS}

    prod_keys = products.ProductKey.to_numpy()
    prod_weight = products._weight.to_numpy()
    prod_price = products.ListPrice.to_numpy()
    prod_cost = products.UnitCost.to_numpy()
    prod_maxq = products._max_qty.to_numpy()
    prod_launch = pd.to_datetime(products.LaunchDate).to_numpy()

    lines = []
    total_days = (END - START).days
    for o, od in enumerate(order_dates):
        od = pd.Timestamp(od)
        # pick an eligible customer: acquired on/before the order date and not churned
        n_eligible = int(np.searchsorted(cust_start, od.to_datetime64(), side="right"))
        cust_idx = None
        for _ in range(25):
            cand = int(rng.integers(0, max(n_eligible, 1)))
            if cust_end[cand] >= od.to_datetime64() and rng.random() < min(1.0, cust_prop[cand] / 2.5):
                cust_idx = cand
                break
        if cust_idx is None:
            cust_idx = max(n_eligible - 1, 0)
        customer_key = cust_idx + 1
        region = cust_region[cust_idx]

        # channel: online share grows from ~25% to ~42%
        t = (od - START).days / total_days
        retail_keys, online_key = stores_by_region[region]
        if rng.random() < 0.25 + 0.17 * t:
            store_key, channel = online_key, "Online"
            ship_days = int(rng.choice([1, 2, 3, 4, 5, 6, 7], p=[0.10, 0.25, 0.25, 0.18, 0.11, 0.07, 0.04]))
        else:
            store_key, channel = int(rng.choice(retail_keys)), "Retail"
            ship_days = 0
        rep_key = int(rng.choice(reps_by_region[region]))
        ship_date = min(od + pd.Timedelta(days=ship_days), END)

        # products available on this date
        available = prod_launch <= od.to_datetime64()
        w = np.where(available, prod_weight, 0)
        n_lines = int(rng.choice([1, 2, 3, 4], p=[0.50, 0.28, 0.15, 0.07]))
        chosen = rng.choice(len(prod_keys), size=n_lines, replace=False, p=w / w.sum())
        disc_order = discount_for(od)
        price_uplift = 1 + 0.03 * (od.year - START.year)  # 3% list price increase per year
        for line_no, p in enumerate(chosen, start=1):
            qty = int(min(prod_maxq[p], 1 + rng.poisson(0.5 if prod_maxq[p] > 1 else 0)))
            disc = disc_order if rng.random() < 0.85 else 0.0
            discount_value = None if rng.random() < 0.01 else disc  # inject blanks
            lines.append({
                "OrderID": f"SO{100000 + o}",
                "OrderLine": line_no,
                "OrderDate": od.date(),
                "ShipDate": ship_date.date(),
                "CustomerKey": customer_key,
                "ProductKey": int(prod_keys[p]),
                "StoreKey": int(store_key),
                "SalesRepKey": rep_key,
                "Quantity": qty,
                "UnitPrice": round(float(prod_price[p]) * price_uplift, 2),
                "UnitCost": round(float(prod_cost[p]) * (1 + 0.02 * (od.year - START.year)), 2),
                "DiscountPct": discount_value,
                "_channel": channel,
                "_disc": disc,
            })
    return pd.DataFrame(lines)


def build_returns(sales: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    sub = sales.merge(products[["ProductKey", "Subcategory", "Category"]], on="ProductKey")
    p = np.full(len(sub), 0.035)
    p += np.where(sub.Subcategory == "Footwear", 0.09, 0)
    p += np.where(sub.Subcategory == "Jackets", 0.05, 0)
    p += np.where(sub.Category == "Apparel", 0.02, 0)
    p += np.where(sub._channel == "Online", 0.035, 0)
    p += np.where(sub._disc >= 0.20, 0.03, 0)
    returned = sub[rng.random(len(sub)) < p].copy()

    reasons = []
    for _, r in returned.iterrows():
        if r.Category == "Apparel":
            probs = [0.55, 0.10, 0.15, 0.15, 0.05]
        elif r._channel == "Online":
            probs = [0.05, 0.25, 0.30, 0.20, 0.20]
        else:
            probs = [0.05, 0.40, 0.20, 0.30, 0.05]
        reasons.append(str(rng.choice(["Wrong Size", "Defective", "Not as Described", "Changed Mind", "Arrived Late"], p=probs)))
    returned["ReturnReason"] = reasons
    returned.loc[rng.random(len(returned)) < 0.03, "ReturnReason"] = None  # inject blanks

    returned["ReturnDate"] = [
        (pd.Timestamp(d) + pd.Timedelta(days=int(rng.integers(2, 31)))).date() for d in returned.ShipDate
    ]
    returned = returned[pd.to_datetime(returned.ReturnDate) <= END]
    returned["ReturnQty"] = [int(rng.integers(1, q + 1)) for q in returned.Quantity]
    returned["ReturnAmount"] = (
        returned.ReturnQty * returned.UnitPrice * (1 - returned._disc)
    ).round(2)
    returned = returned.sort_values("ReturnDate").reset_index(drop=True)
    returned.insert(0, "ReturnID", [f"RT{50000 + i}" for i in range(len(returned))])
    return returned[[
        "ReturnID", "OrderID", "OrderLine", "ReturnDate", "CustomerKey", "ProductKey",
        "StoreKey", "SalesRepKey", "ReturnReason", "ReturnQty", "ReturnAmount",
    ]]


def build_targets(sales: pd.DataFrame, products: pd.DataFrame, stores: pd.DataFrame) -> pd.DataFrame:
    s = sales.merge(products[["ProductKey", "Category"]], on="ProductKey").merge(
        stores[["StoreKey", "Region"]], on="StoreKey")
    s["NetSales"] = s.Quantity * s.UnitPrice * (1 - s._disc)
    s["Year"] = pd.to_datetime(s.OrderDate).dt.year
    s["Month"] = pd.to_datetime(s.OrderDate).dt.month
    actual = s.groupby(["Region", "Category", "Year", "Month"]).NetSales.sum()

    rows = []
    for (region, category, year, month), value in actual.items():
        prev = actual.get((region, category, year - 1, month))
        if prev is None or pd.isna(prev):
            base = value * rng.uniform(0.92, 1.10)  # first year: planned close to actuals
        else:
            base = prev * 1.12 * rng.uniform(0.93, 1.07)  # plan = last year +12% +/- noise
        rows.append((region, category, year, month, round(base / 100) * 100))
    long = pd.DataFrame(rows, columns=["Region", "Category", "Year", "Month", "Target"])
    month_names = {i: pd.Timestamp(2000, i, 1).strftime("%b") for i in range(1, 13)}
    long["Month"] = long.Month.map(month_names)
    wide = long.pivot_table(index=["Year", "Region", "Category"], columns="Month", values="Target").reset_index()
    wide = wide[["Year", "Region", "Category"] + list(month_names.values())]
    wide.columns.name = None
    wide[list(month_names.values())] = wide[list(month_names.values())].round().astype("Int64")
    return wide


# --------------------------------------------------------------------------
# Dirty-data injection for the dimension tables
# --------------------------------------------------------------------------
def dirty_customers(customers: pd.DataFrame) -> pd.DataFrame:
    df = customers.copy()
    idx = rng.choice(len(df), size=int(len(df) * 0.06), replace=False)
    variants = {
        "Consumer": ["consumer", " Consumer ", "CONSUMER"],
        "Small Business": ["small business", "Small business ", "SMALL BUSINESS"],
        "Corporate": ["corporate", " Corporate", "CORPORATE"],
    }
    for i in idx:
        df.at[i, "Segment"] = str(rng.choice(variants[df.at[i, "Segment"]]))
    idx = rng.choice(len(df), size=int(len(df) * 0.04), replace=False)
    for i in idx:
        df.at[i, "City"] = str(rng.choice([df.at[i, "City"].lower(), df.at[i, "City"] + "  ", " " + df.at[i, "City"]]))
    dupes = df.sample(40, random_state=SEED)
    return pd.concat([df, dupes]).sort_values("CustomerKey").reset_index(drop=True)


def dirty_products(products: pd.DataFrame) -> pd.DataFrame:
    df = products.copy()
    idx = rng.choice(len(df), size=10, replace=False)
    for i in idx:
        df.at[i, "ProductName"] = "  " + df.at[i, "ProductName"].replace(" ", "  ", 1) + " "
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "data"))
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    products = build_products()
    stores = build_stores()
    reps = build_salesreps()
    customers = build_customers()
    sales = build_sales(products, customers, stores, reps)
    returns = build_returns(sales, products)
    targets = build_targets(sales, products, stores)

    def write(df: pd.DataFrame, name: str) -> None:
        cols = [c for c in df.columns if not c.startswith("_")]
        df[cols].to_csv(out / name, index=False, encoding="utf-8")
        print(f"  {name:<20} {len(df):>7,} rows")

    print(f"Writing dataset to {out}")
    write(sales, "fact_sales.csv")
    write(returns, "fact_returns.csv")
    write(targets, "targets_wide.csv")
    write(dirty_products(products), "dim_product.csv")
    write(dirty_customers(customers), "dim_customer.csv")
    write(stores, "dim_store.csv")
    write(reps, "dim_salesrep.csv")


if __name__ == "__main__":
    main()

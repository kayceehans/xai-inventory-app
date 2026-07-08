"""
Synthetic dataset generator standing in for the real enterprise transactional
dataset described in Chapter 3 (Section 3.2) of the thesis. Structurally it
mirrors a Kaggle "Store Item Demand Forecasting" style dataset: daily
SKU x Store observations with promotional, price, seasonal, and categorical
attributes, so the modelling and explainability pipeline below is directly
transferable to a real dataset with the same column layout.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

RNG_SEED = 42

STORES = [f"STORE_{i:02d}" for i in range(1, 6)]
REGIONS = {"STORE_01": "North", "STORE_02": "North", "STORE_03": "South", "STORE_04": "South", "STORE_05": "West"}

PRODUCTS = [
    {"sku": "SKU_1001", "name": "Office Paper (500 sheets)", "category": "Office Supplies", "base_price": 4.5},
    {"sku": "SKU_1002", "name": "Stainless Steel Bottle 1L", "category": "Home Goods", "base_price": 12.0},
    {"sku": "SKU_1003", "name": "Wireless Mouse", "category": "Electronics", "base_price": 18.0},
    {"sku": "SKU_1004", "name": "LED Desk Lamp", "category": "Home Goods", "base_price": 22.0},
    {"sku": "SKU_1005", "name": "Notebook (A5, 100pg)", "category": "Office Supplies", "base_price": 2.75},
    {"sku": "SKU_1006", "name": "USB-C Charging Cable", "category": "Electronics", "base_price": 9.0},
    {"sku": "SKU_1007", "name": "Ceramic Coffee Mug", "category": "Home Goods", "base_price": 7.5},
    {"sku": "SKU_1008", "name": "Mechanical Keyboard", "category": "Electronics", "base_price": 45.0},
]

CATEGORY_SEASONALITY = {
    "Office Supplies": 0.9,   # dips on weekends, back-to-school bump
    "Home Goods": 1.0,
    "Electronics": 1.15,      # stronger holiday bump
}


def _holiday_calendar(dates: pd.DatetimeIndex) -> pd.Series:
    """Flags a small set of high-demand calendar periods (illustrative, not a full holiday calendar)."""
    is_holiday_period = np.zeros(len(dates), dtype=bool)
    for d in dates:
        if (d.month == 11 and d.day >= 24) or (d.month == 12 and d.day <= 26):
            is_holiday_period[dates.get_loc(d)] = True
        if d.month == 7 and 1 <= d.day <= 7:
            is_holiday_period[dates.get_loc(d)] = True
        if d.month == 1 and d.day <= 3:
            is_holiday_period[dates.get_loc(d)] = True
    return pd.Series(is_holiday_period, index=dates)


def generate_dataset(n_days: int = 730, seed: int = RNG_SEED) -> pd.DataFrame:
    """Generates a synthetic SKU x Store x Day transactional dataset."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=n_days, freq="D")
    holiday_flags = _holiday_calendar(dates)

    rows = []
    for product in PRODUCTS:
        base_demand = rng.uniform(15, 60)
        for store in STORES:
            store_multiplier = rng.uniform(0.7, 1.3)
            # Random promotional calendar: ~8% of days, in short 3-5 day bursts
            promo_flags = np.zeros(n_days, dtype=bool)
            i = 0
            while i < n_days:
                if rng.random() < 0.03:
                    burst_len = rng.integers(3, 6)
                    promo_flags[i : i + burst_len] = True
                    i += burst_len
                else:
                    i += 1

            price_noise = rng.normal(0, 0.02, size=n_days)
            discount = np.where(promo_flags, rng.uniform(0.1, 0.35, size=n_days), 0.0)
            unit_price = product["base_price"] * (1 + price_noise) * (1 - discount)

            dow = dates.dayofweek.values
            weekend_boost = np.where(dow >= 5, 1.35, 1.0)
            month_seasonality = 1 + 0.25 * np.sin(2 * np.pi * (dates.dayofyear.values / 365.25))
            category_factor = CATEGORY_SEASONALITY[product["category"]]
            holiday_boost = np.where(holiday_flags.values, 1.6 * category_factor, 1.0)
            promo_boost = np.where(promo_flags, 1 + discount * 2.2, 1.0)

            trend = 1 + 0.00025 * np.arange(n_days)  # slow organic growth

            mean_demand = (
                base_demand
                * store_multiplier
                * weekend_boost
                * month_seasonality
                * holiday_boost
                * promo_boost
                * trend
            )
            noise = rng.normal(1.0, 0.12, size=n_days)
            demand = np.maximum(0, np.round(mean_demand * noise))

            for idx, d in enumerate(dates):
                rows.append(
                    {
                        "date": d,
                        "sku": product["sku"],
                        "product_name": product["name"],
                        "category": product["category"],
                        "store": store,
                        "region": REGIONS[store],
                        "unit_price": round(float(unit_price[idx]), 2),
                        "is_promo": bool(promo_flags[idx]),
                        "is_holiday_period": bool(holiday_flags.values[idx]),
                        "units_sold": int(demand[idx]),
                    }
                )

    df = pd.DataFrame(rows).sort_values(["sku", "store", "date"]).reset_index(drop=True)
    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Adds temporal, lag/rolling, price, and target-encoded categorical features (see thesis Section 3.3)."""
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["day_of_week"] = df["date"].dt.dayofweek
    df["week_of_year"] = df["date"].dt.isocalendar().week.astype(int)
    df["month"] = df["date"].dt.month

    df = df.sort_values(["sku", "store", "date"])
    grp = df.groupby(["sku", "store"])["units_sold"]

    df["lag_7_avg"] = grp.transform(lambda s: s.shift(1).rolling(7, min_periods=1).mean())
    df["lag_28_avg"] = grp.transform(lambda s: s.shift(1).rolling(28, min_periods=1).mean())
    df["lag_90_avg"] = grp.transform(lambda s: s.shift(1).rolling(90, min_periods=1).mean())
    df["lag_7_std"] = grp.transform(lambda s: s.shift(1).rolling(7, min_periods=2).std())

    price_grp = df.groupby(["sku", "store"])["unit_price"]
    trailing_avg_price = price_grp.transform(lambda s: s.shift(1).rolling(28, min_periods=1).mean())
    df["price_discount_pct"] = np.where(
        trailing_avg_price > 0, (trailing_avg_price - df["unit_price"]) / trailing_avg_price, 0.0
    )

    # simple smoothed target encoding for category and region, fit on the whole frame here for the demo
    for col in ["category", "region"]:
        means = df.groupby(col)["units_sold"].transform("mean")
        global_mean = df["units_sold"].mean()
        count = df.groupby(col)["units_sold"].transform("count")
        smoothing = 10
        df[f"{col}_encoded"] = (means * count + global_mean * smoothing) / (count + smoothing)

    df[["lag_7_avg", "lag_28_avg", "lag_90_avg", "lag_7_std"]] = df[
        ["lag_7_avg", "lag_28_avg", "lag_90_avg", "lag_7_std"]
    ].fillna(0.0)

    return df


FEATURE_COLUMNS = [
    "day_of_week",
    "week_of_year",
    "month",
    "is_promo",
    "is_holiday_period",
    "unit_price",
    "price_discount_pct",
    "lag_7_avg",
    "lag_28_avg",
    "lag_90_avg",
    "lag_7_std",
    "category_encoded",
    "region_encoded",
]

TARGET_COLUMN = "units_sold"

"""
generate_data.py
================
Generates a realistic e-commerce user session dataset (2023–2024).
Simulates a funnel: Homepage → Product View → Add to Cart → Checkout → Purchase

Run once before launching the dashboard.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

random.seed(42)
np.random.seed(42)

CATEGORIES = ["Electronics", "Fashion", "Home & Kitchen", "Books", "Beauty", "Sports"]
DEVICES = ["Mobile", "Desktop", "Tablet"]
DEVICE_WEIGHTS = [0.55, 0.35, 0.10]
CHANNELS = ["Organic Search", "Paid Ad", "Social Media", "Email Campaign", "Direct"]
CHANNEL_WEIGHTS = [0.30, 0.25, 0.20, 0.15, 0.10]

FUNNEL_RATES = {
    "Electronics":    [1.0, 0.55, 0.30, 0.20, 0.12],
    "Fashion":        [1.0, 0.60, 0.35, 0.22, 0.15],
    "Home & Kitchen": [1.0, 0.50, 0.28, 0.18, 0.10],
    "Books":          [1.0, 0.65, 0.40, 0.30, 0.22],
    "Beauty":         [1.0, 0.58, 0.32, 0.20, 0.13],
    "Sports":         [1.0, 0.52, 0.29, 0.19, 0.11],
}

DEVICE_CONV_MULT = {"Mobile": 0.80, "Desktop": 1.15, "Tablet": 1.00}
STAGES = ["Homepage", "Product View", "Add to Cart", "Checkout", "Purchase"]

PRICE_RANGES = {
    "Electronics":    (5000, 80000),
    "Fashion":        (500,  8000),
    "Home & Kitchen": (800,  15000),
    "Books":          (200,  1500),
    "Beauty":         (300,  5000),
    "Sports":         (600,  12000),
}


def generate_sessions(n=5000):
    records = []
    for i in range(n):
        session_id = f"S{str(i+1).zfill(5)}"
        user_id    = f"U{str(random.randint(1, 3000)).zfill(4)}"
        category   = random.choice(CATEGORIES)
        device     = random.choices(DEVICES, weights=DEVICE_WEIGHTS)[0]
        channel    = random.choices(CHANNELS, weights=CHANNEL_WEIGHTS)[0]

        start  = datetime(2023, 1, 1)
        end    = datetime(2024, 12, 31)
        date   = start + timedelta(days=random.randint(0, (end - start).days))

        if date.weekday() >= 5:
            if random.random() < 0.3:
                date = start + timedelta(days=random.randint(0, (end - start).days))

        rates  = FUNNEL_RATES[category]
        mult   = DEVICE_CONV_MULT[device]
        if channel == "Email Campaign":
            mult *= 1.2

        drop_stage = "Homepage"
        for j, stage in enumerate(STAGES[1:], 1):
            prob = rates[j] * mult
            if random.random() < prob:
                drop_stage = stage
            else:
                break

        lo, hi     = PRICE_RANGES[category]
        item_price = round(random.uniform(lo, hi), -1)
        revenue    = item_price if drop_stage == "Purchase" else 0

        time_on_site = int(np.random.normal(
            180 if drop_stage == "Homepage" else
            320 if drop_stage == "Product View" else
            480 if drop_stage == "Add to Cart" else
            600 if drop_stage == "Checkout" else 720, 90
        ))
        time_on_site = max(10, time_on_site)

        records.append({
            "session_id":   session_id,
            "user_id":      user_id,
            "date":         date.strftime("%Y-%m-%d"),
            "year":         date.year,
            "month":        date.month,
            "month_name":   date.strftime("%B"),
            "quarter":      f"Q{(date.month - 1) // 3 + 1}",
            "day_of_week":  date.strftime("%A"),
            "category":     category,
            "device":       device,
            "channel":      channel,
            "funnel_stage": drop_stage,
            "item_price":   item_price,
            "revenue":      revenue,
            "time_on_site": time_on_site,
            "is_purchase":  drop_stage == "Purchase",
            "is_returning": random.random() < 0.35,
        })

    return pd.DataFrame(records)


if __name__ == "__main__":
    df  = generate_sessions(5000)
    out = os.path.join(os.path.dirname(__file__), "sessions.csv")
    df.to_csv(out, index=False)
    print(f"✓ Generated {len(df)} session records → {out}")
    print(f"  Purchases: {df['is_purchase'].sum()} ({df['is_purchase'].mean()*100:.1f}%)")
    print(f"  Revenue  : ₹{df['revenue'].sum():,.0f}")
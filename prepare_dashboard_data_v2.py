
from pathlib import Path
from itertools import product
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent

DIMS = [
    "city",
    "hour_band",
    "week",
    "experiment_group",
    "hour",
    "month"
]

COSTS = [
    "net_revenue",
    "rider_cost_per_order",
    "packaging_cost",
    "allocated_store_cost",
    "contribution_margin"
]

SUMS = [
    "gmv",
    "net_gmv",
    "refund_amount",
    *COSTS,
    "on_time"
]

# Load source data

required = [
    "order_id",
    "customer_id",
    "city",
    "created_at_ist",
    "gmv",
    "net_gmv",
    "refund_amount",
    "promised_minutes",
    "delivered_minutes",
    *COSTS
]

orders = pd.read_csv(
    ROOT / "orders_with_economics.csv",
    usecols=required
)

experiment = pd.read_csv(
    ROOT / "experiment_assignment.csv",
    usecols=["customer_id", "experiment_group"]
)

if orders["order_id"].duplicated().any():
    raise ValueError("Duplicate order IDs found.")

if experiment["customer_id"].duplicated().any():
    raise ValueError("Duplicate experiment assignments found.")

# Post-launch period

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    errors="raise"
)

orders = orders[
    (orders["created_at_ist"] >= "2026-09-28") &
    (orders["created_at_ist"] < "2026-11-23")
].copy()

orders["week"] = (
    (
        orders["created_at_ist"].dt.normalize()
        - pd.Timestamp("2026-09-28")
    ).dt.days // 7 + 1
).astype(str)

orders["month"] = orders[
    "created_at_ist"
].dt.strftime("%Y-%m")

orders["hour"] = orders[
    "created_at_ist"
].dt.strftime("%H:00")

orders["hour_band"] = np.where(
    orders["created_at_ist"].dt.hour < 4,
    "Night",
    "Day"
)

# Merge experiment assignments

orders = orders.merge(
    experiment,
    on="customer_id",
    how="left",
    validate="many_to_one"
)

if orders["experiment_group"].isna().any():
    raise ValueError("Missing experiment assignments.")

if not set(orders["experiment_group"]) <= {
    "control", "free_delivery"
}:
    raise ValueError("Unexpected experiment groups.")

orders["on_time"] = (
    orders["delivered_minutes"]
    <= orders["promised_minutes"]
).astype(int)

if orders[SUMS + ["customer_id"]].isna().any().any():
    raise ValueError("Missing metric values.")

if (
    (orders["promised_minutes"] <= 0).any()
    or (orders["delivered_minutes"] < 0).any()
):
    raise ValueError("Invalid delivery durations.")

# Validation

night = orders[orders["hour_band"] == "Night"]
day = orders[orders["hour_band"] == "Day"]

checks = {
    "Total orders": len(orders) == 173726,

    "Night orders": len(night) == 29343,

    "Night contribution": np.isclose(
        night["contribution_margin"].sum(),
        -631513.4296,
        atol=0.02,
        rtol=0
    ),

    "Day contribution": np.isclose(
        day["contribution_margin"].sum(),
        14030313.7592,
        atol=0.02,
        rtol=0
    ),

    "Net GMV": np.isclose(
        orders["net_gmv"].sum(),
        95121024.41,
        atol=0.02,
        rtol=0
    ),

    "Night customers":
        night["customer_id"].nunique() == 8968,

    "Night repeat customers":
        night.groupby("customer_id").size().ge(2).sum()
        == 7687,

    "Control night orders":
        (night["experiment_group"] == "control").sum()
        == 13589,

    "Free delivery night orders":
        (night["experiment_group"] == "free_delivery").sum()
        == 15754,

    "Store costs": np.isclose(
        orders["allocated_store_cost"].sum(),
        2060800,
        atol=0.02,
        rtol=0
    )
}

for name, passed in checks.items():
    print(
        f"{'PASS' if passed else 'FAIL'} | {name}"
    )

if not all(checks.values()):
    raise ValueError(
        "Validation failed. Check source data."
    )

# Generate aggregate data for dashboard filters

parts = []

for mask in product([False, True], repeat=len(DIMS)):

    keys = [
        dim
        for dim, active in zip(DIMS, mask)
        if active
    ]

    work = (
        orders
        if keys
        else orders.assign(_total="All")
    )

    group_keys = keys or ["_total"]

    totals = work.groupby(
        group_keys,
        observed=True
    ).agg(
        orders=("order_id", "size"),
        **{
            f"sum_{column}": (column, "sum")
            for column in SUMS
        }
    ).reset_index()

    customers = work.groupby(
        group_keys + ["customer_id"],
        observed=True
    ).size().rename("n").reset_index()

    customers["repeat"] = (
        customers["n"] >= 2
    ).astype(int)

    customer_summary = customers.groupby(
        group_keys,
        observed=True
    ).agg(
        customers=("customer_id", "size"),
        repeat_customers=("repeat", "sum")
    ).reset_index()

    result = totals.merge(
        customer_summary,
        on=group_keys,
        validate="one_to_one"
    )

    for dim in DIMS:
        if dim not in keys:
            result[dim] = "All"

    result = result.drop(
        columns="_total",
        errors="ignore"
    )

    parts.append(result)

dashboard = pd.concat(
    parts,
    ignore_index=True
)

dashboard = dashboard[
    DIMS
    + ["orders", "customers", "repeat_customers"]
    + [f"sum_{column}" for column in SUMS]
]

assert not dashboard.duplicated(DIMS).any()

# Suppress small customer groups

dashboard = dashboard[
    dashboard["customers"] >= 10
]

dashboard.to_csv(
    ROOT / "dashboard_metrics.csv",
    index=False
)

print("\nSUCCESS: dashboard_metrics.csv created!")
print(f"Aggregate rows: {len(dashboard):,}")

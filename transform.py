"""Independent CSV transformation using only Python's standard library."""

import csv
import hashlib
import os
import random
from decimal import Decimal

SCENARIOS = int(os.environ.get("JOB_SCENARIOS", "10000"))
if SCENARIOS < 1:
    raise ValueError("JOB_SCENARIOS must be a positive integer")


def transform_row(row):
    price = Decimal(row["price"])
    quantity = int(row["quantity"])
    revenue = price * quantity
    seed = hashlib.sha256(
        f'{row["product"]}\0{price}\0{quantity}'.encode("utf-8")
    ).digest()
    generator = random.Random(seed)
    total_profit = 0.0
    losses = 0
    revenue_value = float(revenue)

    for _ in range(SCENARIOS):
        discount = generator.uniform(0.0, 0.20)
        return_rate = generator.uniform(0.0, 0.12)
        cost_rate = generator.uniform(0.45, 0.85)
        shipping_cost = generator.uniform(0.50, 3.00) * quantity
        profit = revenue_value * ((1 - discount) * (1 - return_rate) - cost_rate) - shipping_cost
        total_profit += profit
        losses += profit < 0

    return {
        "product": row["product"],
        "revenue": revenue,
        "estimated_profit": f"{total_profit / SCENARIOS:.2f}",
        "loss_probability": f"{losses / SCENARIOS:.4f}",
    }


print("Processing CSV chunk", flush=True)
count = 0
with open(os.environ["JOB_INPUT_PATH"], newline="") as src, open(
    os.environ["JOB_OUTPUT_PATH"], "w", newline=""
) as dst:
    reader = csv.DictReader(src)
    writer = csv.DictWriter(
        dst,
        fieldnames=["product", "revenue", "estimated_profit", "loss_probability"],
        lineterminator="\n",
    )
    writer.writeheader()
    for count, row in enumerate(reader, 1):
        writer.writerow(transform_row(row))
        if count % 25000 == 0:
            print(f"Processed {count:,} rows", flush=True)
print(f"Finished {count:,} rows", flush=True)

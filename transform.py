"""Independent CSV transformation using only Python's standard library."""

import csv
import os
from decimal import Decimal

print("Processing CSV chunk", flush=True)
count = 0
with open(os.environ["JOB_INPUT_PATH"], newline="") as src, open(
    os.environ["JOB_OUTPUT_PATH"], "w", newline=""
) as dst:
    reader = csv.DictReader(src)
    writer = csv.DictWriter(dst, fieldnames=["product", "revenue"], lineterminator="\n")
    writer.writeheader()
    for count, row in enumerate(reader, 1):
        writer.writerow({
            "product": row["product"],
            "revenue": Decimal(row["price"]) * int(row["quantity"]),
        })
        if count % 25000 == 0:
            print(f"Processed {count:,} rows", flush=True)
print(f"Finished {count:,} rows", flush=True)

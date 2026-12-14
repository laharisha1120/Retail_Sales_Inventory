"""Generate the sample input files in data/ (deterministic). Includes deliberate bad rows for testing."""
import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
random.seed(42)

PRODUCTS = [
    ("P001", "Basmati Rice 5kg", "Grocery", 450, 60, "Agro Foods"),
    ("P002", "Sunflower Oil 1L", "Grocery", 160, 14, "Agro Foods"),
    ("P003", "Toor Dal 1kg", "Grocery", 140, 35, "Agro Foods"),
    ("P004", "Green Tea 100 bags", "Beverages", 220, 8, "LeafCo"),
    ("P005", "Instant Coffee 200g", "Beverages", 380, 25, "LeafCo"),
    ("P006", "Notebook A4 (pack of 5)", "Stationery", 250, 40, "PaperPlus"),
    ("P007", "Gel Pen (box of 10)", "Stationery", 90, 5, "PaperPlus"),
    ("P008", "Bath Soap (pack of 4)", "Personal Care", 150, 50, "CleanCare"),
    ("P009", "Shampoo 340ml", "Personal Care", 310, 18, "CleanCare"),
    ("P010", "LED Bulb 9W", "Electrical", 110, 70, "BrightLite"),
    ("P011", "Extension Board", "Electrical", 420, 12, "BrightLite"),
    ("P012", "Biscuits Family Pack", "Snacks", 60, 90, "CrunchIt"),
]
# Deliberately bad / edge-case product rows
BAD_PRODUCTS = [
    ("P003", "Toor Dal 1kg (duplicate)", "Grocery", 145, 30, "Agro Foods"),   # duplicate product
    ("P013", "Mystery Item", "Snacks", "", 20, "CrunchIt"),                    # missing price
    ("P014", "Broken Stock Item", "Snacks", 40, "abc", "CrunchIt"),            # non-numeric stock
]

with (DATA / "products.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["product_id", "name", "category", "price", "stock", "supplier"])
    w.writerows(PRODUCTS + BAD_PRODUCTS)

# Sales Jan-Jun 2025; April deliberately has NO sales
sales, n = [], 1
months = [1, 2, 3, 5, 6]
for month in months:
    for _ in range(random.randint(28, 36)):
        day = random.randint(1, 28)
        pid = random.choices([p[0] for p in PRODUCTS], weights=[8, 6, 7, 3, 4, 5, 6, 6, 4, 5, 2, 9])[0]
        disc = random.choice([0, 0, 0, 5, 10])
        sales.append({"sale_id": f"S{n:04d}", "product_id": pid, "quantity": random.randint(1, 6),
                      "sale_date": date(2025, month, day).isoformat(), "discount_pct": disc})
        n += 1

bad_sales = [
    {"sale_id": "S9001", "product_id": "P999", "quantity": 2, "sale_date": "2025-02-10", "discount_pct": 0},   # unknown product
    {"sale_id": "S9002", "product_id": "P001", "quantity": -3, "sale_date": "2025-02-11", "discount_pct": 0},  # negative qty
    {"sale_id": "S9003", "product_id": "P002", "quantity": 1, "sale_date": "2025-13-45", "discount_pct": 0},   # invalid date
    {"sale_id": "S0001", "product_id": "P001", "quantity": 1, "sale_date": "2025-01-05", "discount_pct": 0},   # duplicate sale id
    {"sale_id": "S9004", "product_id": "P005", "quantity": 2, "sale_date": "2025-03-03", "discount_pct": 150}, # bad discount
]

with (DATA / "sales.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(sales[0].keys()))
    w.writeheader()
    w.writerows(sales[: len(sales) - 20])          # most sales in CSV
    w.writerows(bad_sales)

# Remaining sales arrive as JSON, to show both formats
(DATA / "sales.json").write_text(json.dumps(sales[len(sales) - 20:], indent=2), encoding="utf-8")
print(f"Wrote {len(PRODUCTS)+len(BAD_PRODUCTS)} product rows and {len(sales)+len(bad_sales)} sale rows to {DATA}")

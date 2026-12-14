"""Retail Sales and Inventory Analysis - entry point.

Usage:
    python main.py                       interactive menu
    python main.py --report              load data, write report + charts + CSV, no menu
    python main.py --report --reorder-level 15
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from retail import analysis, charts, loader, report  # noqa: E402
from retail.database import RetailDB                  # noqa: E402
from retail.logger import LOG_FILE, get_logger        # noqa: E402
from retail.validation import ValidationError         # noqa: E402

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "output"
DB_PATH = OUT_DIR / "retail.db"
log = get_logger()


def load_all(db: RetailDB) -> None:
    """Load products then sales (CSV + JSON) into SQLite, reporting rejected rows."""
    try:
        products, bad_p = loader.load_products(DATA_DIR / "products.csv")
    except (FileNotFoundError, ValueError) as exc:
        log.error("cannot load products: %s", exc)
        print(f"Could not load products: {exc}")
        return
    db.insert_products(products)
    print(f"Products: {len(products)} valid, {len(bad_p)} rejected")
    known = db.product_ids()
    for name in ("sales.csv", "sales.json"):
        try:
            sales, bad_s = loader.load_sales(DATA_DIR / name, known, db.sale_ids())
        except (FileNotFoundError, ValueError) as exc:
            log.error("cannot load %s: %s", name, exc)
            print(f"Could not load {name}: {exc}")
            continue
        db.insert_sales(sales)
        print(f"{name}: {len(sales)} valid, {len(bad_s)} rejected")
    print(f"(rejected rows are recorded in {LOG_FILE.relative_to(ROOT)})")


def generate_outputs(db: RetailDB, reorder_level: int) -> None:
    OUT_DIR.mkdir(exist_ok=True)
    charts.use_headless_backend()
    products, sales = db.products_df(), db.sales_df()
    text = report.build_report(products, sales, reorder_level)
    (OUT_DIR / "sales_inventory_report.txt").write_text(text, encoding="utf-8")
    df = analysis.sales_with_revenue(products, sales)
    if not df.empty:
        charts.monthly_sales_chart(analysis.monthly_revenue(df), OUT_DIR / "monthly_sales.png")
        charts.top_products_chart(analysis.top_selling(df, 5), OUT_DIR / "top_products.png")
    analysis.low_stock(products, reorder_level).to_csv(OUT_DIR / "low_stock.csv", index=False)
    print(text)
    print("Saved: sales_inventory_report.txt, monthly_sales.png, top_products.png, low_stock.csv in output/")


def ask_int(prompt: str, default=None):
    raw = input(prompt).strip()
    if not raw and default is not None:
        return default
    try:
        return int(raw)
    except ValueError:
        print("Please enter a whole number.")
        return None


MENU = """
===== Retail Sales & Inventory =====
 1. Load / reload data files
 2. Search product
 3. Update product price / stock
 4. Sales & inventory report
 5. Low-stock alerts
 6. Show charts (also saved to output/)
 7. Export low-stock products to CSV
 0. Exit
"""


def menu(db: RetailDB, reorder_level: int) -> None:
    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()
        try:
            if choice == "1":
                load_all(db)
            elif choice == "2":
                result = db.search_products(input("Search (id, name or category): "))
                print(result.to_string(index=False) if not result.empty else "No matching products.")
            elif choice == "3":
                pid = input("Product ID: ").strip().upper()
                price = input("New price (blank = keep): ").strip() or None
                stock = input("New stock (blank = keep): ").strip() or None
                print("Updated." if db.update_product(pid, price, stock) else f"Product '{pid}' not found.")
            elif choice == "4":
                print(report.build_report(db.products_df(), db.sales_df(), reorder_level))
            elif choice == "5":
                level = ask_int(f"Reorder level [{reorder_level}]: ", reorder_level)
                if level is not None:
                    reorder_level = level
                    low = analysis.low_stock(db.products_df(), level)
                    print(low.to_string(index=False) if not low.empty else "No products below that level.")
            elif choice == "6":
                df = analysis.sales_with_revenue(db.products_df(), db.sales_df())
                if df.empty:
                    print("No sales data to chart.")
                else:
                    OUT_DIR.mkdir(exist_ok=True)
                    charts.monthly_sales_chart(analysis.monthly_revenue(df), OUT_DIR / "monthly_sales.png", show=True)
                    charts.top_products_chart(analysis.top_selling(df, 5), OUT_DIR / "top_products.png", show=True)
            elif choice == "7":
                OUT_DIR.mkdir(exist_ok=True)
                path = OUT_DIR / "low_stock.csv"
                analysis.low_stock(db.products_df(), reorder_level).to_csv(path, index=False)
                print(f"Exported to {path.relative_to(ROOT)}")
            elif choice == "0":
                print("Goodbye!")
                return
            else:
                print("Invalid option, try again.")
        except (ValidationError, ValueError) as exc:
            log.error("menu action %s failed: %s", choice, exc)
            print(f"Error: {exc}")


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="Retail Sales and Inventory Analysis")
    parser.add_argument("--report", action="store_true", help="run non-interactively and write outputs")
    parser.add_argument("--reorder-level", type=int, default=20, help="stock level that triggers a low-stock alert")
    args = parser.parse_args(argv)

    OUT_DIR.mkdir(exist_ok=True)
    db = RetailDB(DB_PATH)
    try:
        if not db.product_ids():
            load_all(db)
        if args.report:
            generate_outputs(db, args.reorder_level)
        else:
            menu(db, args.reorder_level)
    finally:
        db.close()


if __name__ == "__main__":
    main()

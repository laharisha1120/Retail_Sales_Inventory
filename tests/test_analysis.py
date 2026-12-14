import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd
from retail import analysis
from retail.database import RetailDB
from retail.models import Product, Sale

PRODUCTS = [Product("P001", "Rice", "Grocery", 100.0, 5), Product("P002", "Pen", "Stationery", 10.0, 50)]
SALES = [
    Sale("S1", "P001", 2, "2025-01-10", 0),
    Sale("S2", "P002", 10, "2025-01-15", 10),
    Sale("S3", "P001", 1, "2025-03-02", 0),    # February has no sales
]


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.db = RetailDB(":memory:")
        self.db.insert_products(PRODUCTS)
        self.db.insert_sales(SALES)
        self.products, self.sales = self.db.products_df(), self.db.sales_df()
        self.df = analysis.sales_with_revenue(self.products, self.sales)

    def test_total_revenue_with_discount(self):
        # 2*100 + 10*10*0.9 + 1*100 = 390
        self.assertEqual(analysis.total_sales(self.df)["revenue"], 390.0)

    def test_revenue_by_product(self):
        r = analysis.revenue_by_product(self.df).set_index("product_id")
        self.assertEqual(r.loc["P001", "revenue"], 300.0)
        self.assertEqual(r.loc["P002", "units_sold"], 10)

    def test_top_selling_orders_by_units(self):
        self.assertEqual(analysis.top_selling(self.df, 1).iloc[0]["product_id"], "P002")

    def test_monthly_revenue_fills_empty_month(self):
        m = analysis.monthly_revenue(self.df).set_index("month")
        self.assertEqual(list(m.index), ["2025-01", "2025-02", "2025-03"])
        self.assertEqual(m.loc["2025-02", "revenue"], 0)

    def test_low_stock(self):
        low = analysis.low_stock(self.products, 5)
        self.assertEqual(list(low["product_id"]), ["P001"])
        self.assertEqual(low.iloc[0]["shortfall"], 0)

    def test_negative_reorder_level(self):
        with self.assertRaises(ValueError):
            analysis.low_stock(self.products, -1)

    def test_empty_sales(self):
        empty = analysis.sales_with_revenue(self.products, self.sales.iloc[0:0])
        self.assertEqual(analysis.total_sales(empty)["revenue"], 0.0)
        self.assertTrue(analysis.monthly_revenue(empty).empty)


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.db = RetailDB(":memory:")
        self.db.insert_products(PRODUCTS)

    def test_search_by_name_case_insensitive(self):
        self.assertEqual(len(self.db.search_products("rice")), 1)

    def test_search_no_match(self):
        self.assertTrue(self.db.search_products("zzz").empty)

    def test_update_product(self):
        self.assertTrue(self.db.update_product("p001", price="120", stock="7"))
        row = self.db.products_df().set_index("product_id").loc["P001"]
        self.assertEqual((row["price"], row["stock"]), (120.0, 7))

    def test_update_unknown_product(self):
        self.assertFalse(self.db.update_product("P999", price="5"))

    def test_duplicate_product_ignored(self):
        self.db.insert_products([Product("P001", "Dup", "X", 1.0, 1)])
        self.assertEqual(len(self.db.products_df()), 2)


if __name__ == "__main__":
    unittest.main()

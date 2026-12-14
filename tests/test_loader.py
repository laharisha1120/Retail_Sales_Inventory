import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from retail import loader


class LoaderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def write(self, name, text):
        p = self.tmp / name
        p.write_text(text, encoding="utf-8")
        return p

    def test_duplicate_and_missing_price_products(self):
        p = self.write("p.csv", "product_id,name,category,price,stock,supplier\n"
                                "P001,A,G,10,5,s\nP001,B,G,12,5,s\nP002,C,G,,5,s\n")
        valid, rejected = loader.load_products(p)
        self.assertEqual(len(valid), 1)
        self.assertEqual(len(rejected), 2)

    def test_sales_json_and_rejections(self):
        data = [{"sale_id": "S1", "product_id": "P001", "quantity": 1, "sale_date": "2025-01-01"},
                {"sale_id": "S2", "product_id": "P404", "quantity": 1, "sale_date": "2025-01-01"},
                {"sale_id": "S1", "product_id": "P001", "quantity": 1, "sale_date": "2025-01-02"}]
        p = self.write("s.json", json.dumps(data))
        valid, rejected = loader.load_sales(p, {"P001"})
        self.assertEqual(len(valid), 1)
        self.assertEqual(len(rejected), 2)

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            loader.read_records(self.tmp / "nope.csv")

    def test_malformed_json(self):
        with self.assertRaises(json.JSONDecodeError):
            loader.read_records(self.write("bad.json", "{not json"))

    def test_empty_csv(self):
        p = self.write("e.csv", "product_id,name,category,price,stock,supplier\n")
        self.assertEqual(loader.load_products(p), ([], []))


if __name__ == "__main__":
    unittest.main()

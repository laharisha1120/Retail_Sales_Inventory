import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from retail.validation import ValidationError, validate_product, validate_sale, parse_date, parse_quantity

GOOD_PRODUCT = {"product_id": "p001", "name": "Rice", "category": "Grocery", "price": "450", "stock": "10", "supplier": "X"}
GOOD_SALE = {"sale_id": "S1", "product_id": "P001", "quantity": "2", "sale_date": "2025-01-05", "discount_pct": "0"}


class ProductValidation(unittest.TestCase):
    def test_valid_product_normalises_id(self):
        self.assertEqual(validate_product(GOOD_PRODUCT).product_id, "P001")

    def test_missing_price(self):
        with self.assertRaisesRegex(ValidationError, "missing price"):
            validate_product({**GOOD_PRODUCT, "price": ""})

    def test_negative_price(self):
        with self.assertRaises(ValidationError):
            validate_product({**GOOD_PRODUCT, "price": "-5"})

    def test_bad_stock(self):
        with self.assertRaises(ValidationError):
            validate_product({**GOOD_PRODUCT, "stock": "abc"})

    def test_bad_product_id(self):
        with self.assertRaises(ValidationError):
            validate_product({**GOOD_PRODUCT, "product_id": "XYZ"})


class SaleValidation(unittest.TestCase):
    known = {"P001"}

    def test_valid_sale(self):
        self.assertEqual(validate_sale(GOOD_SALE, self.known).quantity, 2)

    def test_unknown_product(self):
        with self.assertRaisesRegex(ValidationError, "unknown product_id"):
            validate_sale({**GOOD_SALE, "product_id": "P999"}, self.known)

    def test_negative_quantity(self):
        with self.assertRaises(ValidationError):
            validate_sale({**GOOD_SALE, "quantity": "-1"}, self.known)

    def test_zero_quantity_rejected_for_sales(self):
        with self.assertRaises(ValidationError):
            parse_quantity("0")

    def test_invalid_date(self):
        with self.assertRaisesRegex(ValidationError, "invalid date"):
            parse_date("2025-13-45")

    def test_discount_out_of_range(self):
        with self.assertRaises(ValidationError):
            validate_sale({**GOOD_SALE, "discount_pct": "150"}, self.known)


if __name__ == "__main__":
    unittest.main()

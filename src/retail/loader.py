"""Load products / sales from CSV or JSON files, validating every record."""
import csv
import json
from pathlib import Path

from .logger import get_logger
from .validation import ValidationError, validate_product, validate_sale

log = get_logger()


def read_records(path) -> list:
    """Read a .csv or .json file into a list of dicts. Raises on unreadable files."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"file not found: {path}")
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with path.open(newline="", encoding="utf-8") as fh:
            return list(csv.DictReader(fh))
    if suffix == ".json":
        with path.open(encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, list):
            raise ValueError(f"{path.name}: JSON root must be a list of records")
        return data
    raise ValueError(f"unsupported file type: {suffix}")


def load_products(path):
    """Return (valid_products, rejected). Duplicate product IDs keep the first occurrence."""
    valid, rejected, seen = [], [], set()
    for line_no, raw in enumerate(read_records(path), start=1):
        try:
            product = validate_product(raw)
            if product.product_id in seen:
                raise ValidationError(f"duplicate product_id '{product.product_id}'")
            seen.add(product.product_id)
            valid.append(product)
        except ValidationError as exc:
            log.error("%s record %d rejected: %s | %s", Path(path).name, line_no, exc, raw)
            rejected.append((line_no, str(exc), raw))
    log.info("%s: %d products loaded, %d rejected", Path(path).name, len(valid), len(rejected))
    return valid, rejected


def load_sales(path, known_product_ids, already_seen_ids=None):
    """Return (valid_sales, rejected). Duplicate sale IDs are rejected."""
    valid, rejected = [], []
    seen = set(already_seen_ids or ())
    for line_no, raw in enumerate(read_records(path), start=1):
        try:
            sale = validate_sale(raw, known_product_ids)
            if sale.sale_id in seen:
                raise ValidationError(f"duplicate sale_id '{sale.sale_id}'")
            seen.add(sale.sale_id)
            valid.append(sale)
        except ValidationError as exc:
            log.error("%s record %d rejected: %s | %s", Path(path).name, line_no, exc, raw)
            rejected.append((line_no, str(exc), raw))
    log.info("%s: %d sales loaded, %d rejected", Path(path).name, len(valid), len(rejected))
    return valid, rejected

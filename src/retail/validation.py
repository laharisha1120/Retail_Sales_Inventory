"""Validation of raw (dict) records. Each function returns a clean model or raises ValidationError."""
import re
from datetime import datetime

from .models import Product, Sale

PRODUCT_ID_RE = re.compile(r"^P\d{3,}$")


class ValidationError(ValueError):
    """Raised when a record is malformed."""


def _clean(value) -> str:
    return "" if value is None else str(value).strip()


def parse_product_id(value) -> str:
    pid = _clean(value).upper()
    if not pid:
        raise ValidationError("missing product_id")
    if not PRODUCT_ID_RE.match(pid):
        raise ValidationError(f"invalid product_id '{pid}' (expected like P001)")
    return pid


def parse_price(value) -> float:
    text = _clean(value)
    if not text:
        raise ValidationError("missing price")
    try:
        price = float(text)
    except ValueError:
        raise ValidationError(f"price '{text}' is not a number")
    if price <= 0:
        raise ValidationError(f"price must be positive, got {price}")
    return round(price, 2)


def parse_quantity(value, allow_zero: bool = False) -> int:
    text = _clean(value)
    if not text:
        raise ValidationError("missing quantity")
    try:
        qty = int(float(text))
        if float(text) != qty:
            raise ValueError
    except ValueError:
        raise ValidationError(f"quantity '{text}' is not a whole number")
    if qty < 0 or (qty == 0 and not allow_zero):
        raise ValidationError(f"quantity must be positive, got {qty}")
    return qty


def parse_date(value) -> str:
    text = _clean(value)
    if not text:
        raise ValidationError("missing date")
    try:
        return datetime.strptime(text, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise ValidationError(f"invalid date '{text}' (expected YYYY-MM-DD)")


def validate_product(raw: dict) -> Product:
    name = _clean(raw.get("name"))
    if not name:
        raise ValidationError("missing product name")
    return Product(
        product_id=parse_product_id(raw.get("product_id")),
        name=name,
        category=_clean(raw.get("category")) or "Uncategorised",
        price=parse_price(raw.get("price")),
        stock=parse_quantity(raw.get("stock"), allow_zero=True),
        supplier=_clean(raw.get("supplier")),
    )


def validate_sale(raw: dict, known_product_ids: set) -> Sale:
    sale_id = _clean(raw.get("sale_id"))
    if not sale_id:
        raise ValidationError("missing sale_id")
    pid = parse_product_id(raw.get("product_id"))
    if pid not in known_product_ids:
        raise ValidationError(f"unknown product_id '{pid}'")
    discount_text = _clean(raw.get("discount_pct")) or "0"
    try:
        discount = float(discount_text)
    except ValueError:
        raise ValidationError(f"discount '{discount_text}' is not a number")
    if not 0 <= discount <= 100:
        raise ValidationError(f"discount must be between 0 and 100, got {discount}")
    return Sale(
        sale_id=sale_id,
        product_id=pid,
        quantity=parse_quantity(raw.get("quantity")),
        sale_date=parse_date(raw.get("sale_date")),
        discount_pct=discount,
    )

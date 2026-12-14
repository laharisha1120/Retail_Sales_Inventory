"""Structured records for products and sales."""
from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class Product:
    product_id: str
    name: str
    category: str
    price: float
    stock: int
    supplier: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class Sale:
    sale_id: str
    product_id: str
    quantity: int
    sale_date: str          # ISO format YYYY-MM-DD
    discount_pct: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)

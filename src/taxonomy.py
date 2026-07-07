from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProductType:
    product_type_id: str
    category_id: str
    product_type_name: str
    risk_focus: tuple[str, ...]
    requires_extra_review: bool
    notes: str


def load_product_types(path: Path) -> list[ProductType]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return [
            ProductType(
                product_type_id=row["product_type_id"].strip(),
                category_id=row["category_id"].strip(),
                product_type_name=row["product_type_name"].strip(),
                risk_focus=_split(row["risk_focus"]),
                requires_extra_review=row["requires_extra_review"].strip().lower() == "true",
                notes=row["notes"].strip(),
            )
            for row in reader
        ]


def product_types_for_category(product_types: list[ProductType], category_id: str) -> list[ProductType]:
    return [item for item in product_types if item.category_id == category_id]


def find_product_type(product_types: list[ProductType], product_type_id: str) -> ProductType | None:
    return next((item for item in product_types if item.product_type_id == product_type_id), None)


def _split(value: str) -> tuple[str, ...]:
    return tuple(item.strip() for item in value.split(";") if item.strip())

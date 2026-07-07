from __future__ import annotations

from io import StringIO

import pandas as pd

from src.risk_detector import Category, Rule, detect_risks
from src.taxonomy import ProductType, find_product_type
from src.localization import action_zh, suggestion_zh, violation_type_zh


BATCH_COLUMNS = [
    "sku",
    "marketplace",
    "category_id",
    "product_type_id",
    "title",
    "bullet_1",
    "bullet_2",
    "bullet_3",
    "bullet_4",
    "bullet_5",
]


def batch_template_csv() -> str:
    df = pd.DataFrame(
        [
            {
                "sku": "SKU-001",
                "marketplace": "US",
                "category_id": "beauty",
                "product_type_id": "beauty_skin_serum",
                "title": "World's No.1 whitening cream",
                "bullet_1": "Clinically proven to remove spots in 7 days.",
                "bullet_2": "Gentle texture for daily skincare routines.",
                "bullet_3": "",
                "bullet_4": "",
                "bullet_5": "",
            },
            {
                "sku": "SKU-002",
                "marketplace": "US",
                "category_id": "electronics",
                "product_type_id": "electronics_charger",
                "title": "UL certified fast charger",
                "bullet_1": "Quick charge power adapter with lithium battery pack.",
                "bullet_2": "Compatible with iPhone style devices.",
                "bullet_3": "",
                "bullet_4": "",
                "bullet_5": "",
            },
        ],
        columns=BATCH_COLUMNS,
    )
    return df.to_csv(index=False)


def read_batch_csv(uploaded_file) -> pd.DataFrame:
    return pd.read_csv(uploaded_file).fillna("")


def validate_batch_df(df: pd.DataFrame) -> list[str]:
    required = {"marketplace", "category_id", "title"}
    missing = sorted(required - set(df.columns))
    errors = [f"缺少必填列：{', '.join(missing)}"] if missing else []
    if len(df) > 500:
        errors.append("单次 Demo 批量检测最多支持 500 行。")
    return errors


def run_batch_detection(
    df: pd.DataFrame,
    rules: list[Rule],
    categories: list[Category],
    product_types: list[ProductType],
) -> pd.DataFrame:
    rows = []
    category_names = {item.category_id: item.category_name for item in categories}

    for index, row in df.iterrows():
        category_id = str(row.get("category_id", "")).strip() or "all"
        marketplace = str(row.get("marketplace", "")).strip() or "US"
        product_type_id = str(row.get("product_type_id", "")).strip()
        product_type = find_product_type(product_types, product_type_id) if product_type_id else None
        text = _listing_text(row)
        result = detect_risks(text, category_id, rules, categories, marketplace)
        hits = result["hits"]

        rows.append(
            {
                "row_id": index + 1,
                "sku": str(row.get("sku", "")).strip(),
                "marketplace": marketplace,
                "category_id": category_id,
                "category_name": category_names.get(category_id, category_id),
                "product_type_id": product_type_id,
                "product_type_name": product_type.product_type_name if product_type else "",
                "风险等级": result["overall_label"],
                "风险分": result["risk_score"],
                "命中数量": len(hits),
                "违规类型": "; ".join(sorted({violation_type_zh(hit.rule.violation_type) for hit in hits})),
                "违规类型_英文": "; ".join(sorted({hit.rule.violation_type for hit in hits})),
                "命中表达": "; ".join(hit.matched_text for hit in hits),
                "建议动作": "; ".join(sorted({action_zh(hit.rule.enforcement_action) for hit in hits})),
                "建议动作_英文": "; ".join(sorted({hit.rule.enforcement_action for hit in hits})),
                "修改建议": " | ".join(
                    suggestion_zh(hit.rule.violation_type, hit.rule.suggestion) for hit in hits[:5]
                ),
                "Product Type重点风险": "; ".join(
                    violation_type_zh(item) for item in product_type.risk_focus
                )
                if product_type
                else "",
                "处置摘要": result["action_summary"],
            }
        )

    return pd.DataFrame(rows)


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    buffer = StringIO()
    df.to_csv(buffer, index=False)
    return ("\ufeff" + buffer.getvalue()).encode("utf-8")


def _listing_text(row: pd.Series) -> str:
    parts = [f"Title: {str(row.get('title', '')).strip()}"]
    for index in range(1, 6):
        value = str(row.get(f"bullet_{index}", "")).strip()
        if value:
            parts.append(f"Bullet {index}: {value}")
    return "\n".join(parts)

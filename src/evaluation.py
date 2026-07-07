from __future__ import annotations

import csv
from pathlib import Path

from src.risk_detector import Category, Rule, detect_risks


def load_evaluation_cases(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def evaluate_rules(
    cases: list[dict[str, str]],
    rules: list[Rule],
    categories: list[Category],
) -> dict:
    rows = []
    total_expected = 0
    total_detected = 0
    total_matched = 0

    for case in cases:
        text = _case_text(case)
        expected = _split_expected(case.get("expected_violation_types", ""))
        result = detect_risks(
            text=text,
            category_id=case["category_id"],
            rules=rules,
            categories=categories,
            marketplace=case["marketplace"],
        )
        detected = {hit.rule.violation_type for hit in result["hits"]}
        matched = expected & detected

        total_expected += len(expected)
        total_detected += len(detected)
        total_matched += len(matched)
        rows.append(
            {
                "case_id": case["case_id"],
                "category_id": case["category_id"],
                "expected": ", ".join(sorted(expected)) or "None",
                "detected": ", ".join(sorted(detected)) or "None",
                "matched": ", ".join(sorted(matched)) or "None",
                "missed": ", ".join(sorted(expected - detected)) or "None",
                "extra": ", ".join(sorted(detected - expected)) or "None",
            }
        )

    precision = total_matched / total_detected if total_detected else 1.0
    recall = total_matched / total_expected if total_expected else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "total_cases": len(cases),
        "rows": rows,
    }


def _case_text(case: dict[str, str]) -> str:
    parts = [f"Title: {case.get('title', '').strip()}"]
    for index in range(1, 6):
        value = case.get(f"bullet_{index}", "").strip()
        if value:
            parts.append(f"Bullet {index}: {value}")
    return "\n".join(parts)


def _split_expected(value: str) -> set[str]:
    return {item.strip() for item in value.split(";") if item.strip()}

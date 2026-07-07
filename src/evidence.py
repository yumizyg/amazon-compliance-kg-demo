from __future__ import annotations

import csv
from pathlib import Path

from src.risk_detector import RiskHit


def load_policy_evidence(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def evidence_for_hits(hits: list[RiskHit], evidence_rows: list[dict[str, str]]) -> list[dict[str, str]]:
    by_type = {row["violation_type"]: row for row in evidence_rows}
    seen: set[str] = set()
    rows: list[dict[str, str]] = []
    for hit in hits:
        row = by_type.get(hit.rule.violation_type)
        if not row or hit.rule.violation_type in seen:
            continue
        seen.add(hit.rule.violation_type)
        rows.append(
            {
                "违规类型": hit.rule.violation_type,
                "政策域": row["policy_area"],
                "证据强度": row["evidence_level"],
                "证据摘要": row["evidence_summary"],
                "官方入口": row["source_url"],
                "复核日期": row["last_reviewed"],
            }
        )
    return rows

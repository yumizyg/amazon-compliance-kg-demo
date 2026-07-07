from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from src.localization import (
    action_zh,
    platform_rule_zh,
    severity_label,
    suggestion_zh,
    violation_type_zh,
)


SEVERITY_ORDER = {
    "low": 1,
    "medium": 2,
    "medium_high": 3,
    "high": 4,
}

SEVERITY_SCORE = {
    "low": 25,
    "medium": 50,
    "medium_high": 72,
    "high": 90,
}

SEVERITY_LABELS = {
    "low": "低风险",
    "medium": "中风险",
    "medium_high": "中高风险",
    "high": "高风险",
}


@dataclass(frozen=True)
class Rule:
    term: str
    aliases: tuple[str, ...]
    violation_type: str
    platform_rule: str
    policy_source: str
    enforcement_action: str
    severity: str
    suggestion: str
    category_scope: tuple[str, ...]
    marketplace_scope: tuple[str, ...]
    description: str

    @property
    def patterns(self) -> tuple[str, ...]:
        return (self.term, *self.aliases)


@dataclass(frozen=True)
class Category:
    category_id: str
    category_name: str
    family: str
    restricted_violation_types: tuple[str, ...]
    requires_approval: bool
    marketplaces: tuple[str, ...]
    notes: str


@dataclass(frozen=True)
class RiskHit:
    matched_text: str
    start: int
    end: int
    rule: Rule
    category_restricted: bool
    marketplace_matched: bool
    final_severity: str

    @property
    def row(self) -> dict[str, str]:
        return {
            "命中表达": self.matched_text,
            "违规类型": violation_type_zh(self.rule.violation_type),
            "违规类型_英文": self.rule.violation_type,
            "风险等级": SEVERITY_LABELS[self.final_severity],
            "规则依据": platform_rule_zh(self.rule.platform_rule),
            "规则依据_英文": self.rule.platform_rule,
            "政策来源": self.rule.policy_source,
            "建议动作": action_zh(self.rule.enforcement_action),
            "建议动作_英文": self.rule.enforcement_action,
            "修改建议": suggestion_zh(self.rule.violation_type, self.rule.suggestion),
        }


def load_rules(path: Path) -> list[Rule]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return [
            Rule(
                term=row["term"].strip(),
                aliases=_split_multi(row["aliases"], "|"),
                violation_type=row["violation_type"].strip(),
                platform_rule=row["platform_rule"].strip(),
                policy_source=row["policy_source"].strip(),
                enforcement_action=row["enforcement_action"].strip(),
                severity=row["severity"].strip(),
                suggestion=row["suggestion"].strip(),
                category_scope=_split_multi(row["category_scope"], ";"),
                marketplace_scope=_split_multi(row["marketplace_scope"], ";"),
                description=row["description"].strip(),
            )
            for row in reader
        ]


def load_categories(path: Path) -> list[Category]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return [
            Category(
                category_id=row["category_id"].strip(),
                category_name=row["category_name"].strip(),
                family=row["family"].strip(),
                restricted_violation_types=_split_multi(
                    row["restricted_violation_types"], ";"
                ),
                requires_approval=_to_bool(row["requires_approval"]),
                marketplaces=_split_multi(row["marketplaces"], ";"),
                notes=row["notes"].strip(),
            )
            for row in reader
        ]


def load_policy_sources(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def detect_risks(
    text: str,
    category_id: str,
    rules: Iterable[Rule],
    categories: Iterable[Category],
    marketplace: str = "US",
) -> dict:
    category = next((item for item in categories if item.category_id == category_id), None)
    category_restrictions = set(category.restricted_violation_types if category else ())
    hits: list[RiskHit] = []

    for rule in rules:
        marketplace_matched = _in_scope(marketplace, rule.marketplace_scope)
        if not marketplace_matched:
            continue
        for pattern in rule.patterns:
            for match in _find_pattern(text, pattern):
                category_matched = _in_scope(category_id, rule.category_scope)
                restricted = rule.violation_type in category_restrictions or category_matched
                final_severity = _escalate(rule.severity, restricted, rule.violation_type)
                hits.append(
                    RiskHit(
                        matched_text=text[match.start() : match.end()],
                        start=match.start(),
                        end=match.end(),
                        rule=rule,
                        category_restricted=restricted,
                        marketplace_matched=marketplace_matched,
                        final_severity=final_severity,
                    )
                )

    deduped_hits = _dedupe_hits(hits)
    overall = _overall_severity(deduped_hits)
    return {
        "is_violation": bool(deduped_hits),
        "overall_severity": overall,
        "overall_label": severity_label(overall),
        "risk_score": _risk_score(deduped_hits, category),
        "hits": deduped_hits,
        "highlighted_text": highlight_text(text, deduped_hits),
        "rewrite": suggest_rewrite(text, deduped_hits),
        "category": category,
        "marketplace": marketplace,
        "approval_notice": _approval_notice(category),
        "policy_sources": sorted({hit.rule.policy_source for hit in deduped_hits}),
        "action_summary": _action_summary(deduped_hits),
    }


def highlight_text(text: str, hits: Iterable[RiskHit]) -> str:
    ordered = sorted(hits, key=lambda item: item.start)
    if not ordered:
        return _escape_html(text)

    parts: list[str] = []
    cursor = 0
    for hit in ordered:
        if hit.start < cursor:
            continue
        parts.append(_escape_html(text[cursor : hit.start]))
        label = SEVERITY_LABELS[hit.final_severity]
        parts.append(
            f'<mark title="{label}: {violation_type_zh(hit.rule.violation_type)}">'
            f"{_escape_html(text[hit.start:hit.end])}</mark>"
        )
        cursor = hit.end
    parts.append(_escape_html(text[cursor:]))
    return "".join(parts)


def suggest_rewrite(text: str, hits: Iterable[RiskHit]) -> str:
    rewritten = text
    replacements = {
        "No.1": "popular",
        "World's No.1": "popular",
        "best": "well-designed",
        "guaranteed": "may help",
        "prevent cancer": "support daily wellness",
        "treat infertility": "support general wellness needs",
        "official quality": "reliable quality",
        "Apple style": "sleek",
        "best on Amazon": "suitable for online shoppers",
        "remove spots": "improve the look of uneven skin tone",
        "FDA approved": "quality checked",
        "clinically proven": "formulated with selected ingredients",
        "kills bugs": "designed for outdoor care",
        "BPA free": "made with listed materials",
    }
    for hit in sorted(hits, key=lambda item: item.start, reverse=True):
        replacement = replacements.get(hit.matched_text, _generic_replacement(hit))
        rewritten = rewritten[: hit.start] + replacement + rewritten[hit.end :]
    return rewritten


def _find_pattern(text: str, pattern: str) -> Iterable[re.Match[str]]:
    escaped = re.escape(pattern.strip())
    if not escaped:
        return []
    if re.search(r"[A-Za-z0-9]", pattern):
        regex = re.compile(rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])", re.IGNORECASE)
    else:
        regex = re.compile(escaped, re.IGNORECASE)
    return list(regex.finditer(text))


def _split_multi(value: str, separator: str) -> tuple[str, ...]:
    return tuple(item.strip() for item in value.split(separator) if item.strip())


def _to_bool(value: str) -> bool:
    return value.strip().lower() in {"true", "1", "yes", "y"}


def _in_scope(value: str, scope: tuple[str, ...]) -> bool:
    normalized = {item.lower() for item in scope}
    return "all" in normalized or value.lower() in normalized


def _dedupe_hits(hits: list[RiskHit]) -> list[RiskHit]:
    best_by_span: dict[tuple[int, int, str], RiskHit] = {}
    for hit in hits:
        key = (hit.start, hit.end, hit.rule.violation_type)
        current = best_by_span.get(key)
        if current is None or SEVERITY_ORDER[hit.final_severity] > SEVERITY_ORDER[current.final_severity]:
            best_by_span[key] = hit

    ranked = sorted(
        best_by_span.values(),
        key=lambda item: (SEVERITY_ORDER[item.final_severity], item.end - item.start),
        reverse=True,
    )
    selected: list[RiskHit] = []
    for hit in ranked:
        if any(_overlaps(hit, existing) for existing in selected):
            continue
        selected.append(hit)
    return sorted(selected, key=lambda item: (item.start, item.end))


def _overall_severity(hits: Iterable[RiskHit]) -> str | None:
    highest: str | None = None
    for hit in hits:
        if highest is None or SEVERITY_ORDER[hit.final_severity] > SEVERITY_ORDER[highest]:
            highest = hit.final_severity
    return highest


def _risk_score(hits: Iterable[RiskHit], category: Category | None) -> int:
    hit_list = list(hits)
    if not hit_list:
        return 10 if category and category.requires_approval else 0
    base = max(SEVERITY_SCORE[hit.final_severity] for hit in hit_list)
    stacking = min(10, max(0, len(hit_list) - 1) * 3)
    approval = 5 if category and category.requires_approval else 0
    return min(100, base + stacking + approval)


def _escalate(base: str, restricted: bool, violation_type: str) -> str:
    if restricted and violation_type in {
        "Medical Claims",
        "FDA/Health Claims",
        "Baby Safety",
        "Child Safety",
        "Weapon Claims",
        "Restricted Product",
    }:
        return "high"
    return base


def _approval_notice(category: Category | None) -> str:
    if category is None:
        return "未识别类目，建议先确认 Amazon browse node 和销售站点。"
    if category.requires_approval:
        return "该类目常见审批或合规文档要求，建议在上架前确认 Seller Central 类目权限。"
    return "该类目未标记为默认审批类目，但具体 ASIN 仍可能触发品牌、危险品或合规审核。"


def _action_summary(hits: Iterable[RiskHit]) -> str:
    actions = [hit.rule.enforcement_action for hit in hits]
    if not actions:
        return "暂无明显平台动作风险。"
    if any("account" in action.lower() or "removal" in action.lower() for action in actions):
        return "存在下架、账号审核或投诉风险，建议优先整改。"
    if any("suppression" in action.lower() or "rejection" in action.lower() for action in actions):
        return "存在 Listing 抑制或广告拒登风险，建议上线前修正文案。"
    return "存在平台要求修改或补充证明材料的风险。"


def _generic_replacement(hit: RiskHit) -> str:
    return suggestion_zh(hit.rule.violation_type, "compliant description")


def _escape_html(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _overlaps(left: RiskHit, right: RiskHit) -> bool:
    return left.start < right.end and right.start < left.end

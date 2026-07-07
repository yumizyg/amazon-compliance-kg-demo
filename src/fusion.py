from __future__ import annotations

from src.risk_detector import RiskHit


RISK_TYPE_KEYWORDS = {
    "Misleading Claims": ["misleading", "夸大", "误导", "absolute", "ranking", "superlative"],
    "Medical Claims": ["medical", "disease", "treat", "cure", "医疗", "治疗", "疾病"],
    "FDA/Health Claims": ["fda", "clinical", "doctor", "health", "临床", "医生"],
    "IP/Brand Misuse": ["ip", "brand", "trademark", "品牌", "商标", "侵权"],
    "Platform Endorsement": ["amazon", "endorsement", "badge", "平台", "背书"],
    "Child Safety": ["child", "kids", "under 3", "儿童", "年龄"],
    "Baby Safety": ["baby", "infant", "newborn", "婴儿", "新生儿"],
    "Pesticide Claims": ["pesticide", "disinfect", "antibacterial", "杀虫", "消毒"],
    "Material Claims": ["bpa", "lead", "non toxic", "材质", "无毒"],
    "Energy/Environmental Claims": ["eco", "green", "biodegradable", "环保"],
    "Battery/Hazmat": ["battery", "lithium", "charger", "hazmat", "锂电", "电池"],
    "Hazardous Materials": ["aerosol", "spray", "oil", "chemical", "dangerous", "危险品"],
    "Review Manipulation": ["review", "rebate", "cashback", "五星", "返现"],
    "Origin Claims": ["made in", "imported", "origin", "制造", "进口"],
    "Warranty Claims": ["warranty", "refund", "money back", "质保", "退款"],
    "Shipping Claims": ["shipping", "delivery", "ships", "发货", "免运费"],
    "Subscription Claims": ["subscription", "renewal", "recurring", "订阅", "续费"],
}


def fuse_llm_with_rules(llm_entities: list[dict[str, str]], hits: list[RiskHit]) -> list[dict[str, str]]:
    fused = []
    for entity in llm_entities:
        text = entity.get("text", "")
        matched_hit = _match_existing_hit(text, hits)
        mapped_type = matched_hit.rule.violation_type if matched_hit else _infer_violation_type(entity)
        fused.append(
            {
                "AI风险表达": text or "未命名风险表达",
                "AI风险类型": entity.get("risk", ""),
                "融合状态": "规则已命中" if matched_hit else "AI补充发现",
                "映射图谱类型": mapped_type or "待扩展规则",
                "原因": entity.get("reason", ""),
                "建议": entity.get("suggestion", ""),
            }
        )
    return fused


def _match_existing_hit(text: str, hits: list[RiskHit]) -> RiskHit | None:
    normalized = text.lower().strip()
    if not normalized:
        return None
    for hit in hits:
        hit_text = hit.matched_text.lower().strip()
        if normalized == hit_text or normalized in hit_text or hit_text in normalized:
            return hit
    return None


def _infer_violation_type(entity: dict[str, str]) -> str:
    haystack = " ".join(
        [entity.get("risk", ""), entity.get("reason", ""), entity.get("suggestion", "")]
    ).lower()
    for violation_type, keywords in RISK_TYPE_KEYWORDS.items():
        if any(keyword.lower() in haystack for keyword in keywords):
            return violation_type
    return ""

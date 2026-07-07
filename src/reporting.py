from __future__ import annotations

from datetime import datetime

from src.risk_detector import RiskHit


def build_markdown_report(
    *,
    marketplace: str,
    category_name: str,
    risk_result: dict,
    hits: list[RiskHit],
    evidence_rows: list[dict[str, str]],
    fusion_rows: list[dict[str, str]],
) -> str:
    lines = [
        "# Amazon 北美站 Listing 合规预检报告",
        "",
        f"- 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 站点：{marketplace}",
        f"- 类目：{category_name}",
        f"- 综合等级：{risk_result['overall_label']}",
        f"- 风险分：{risk_result['risk_score']}/100",
        f"- 命中数量：{len(hits)}",
        "",
        "## 风险命中",
    ]
    if hits:
        for hit in hits:
            lines.extend(
                [
                    f"- `{hit.matched_text}` | {hit.rule.violation_type} | {risk_result['overall_label']}",
                    f"  - 规则依据：{hit.rule.platform_rule}",
                    f"  - 平台动作：{hit.rule.enforcement_action}",
                    f"  - 修改建议：{hit.rule.suggestion}",
                ]
            )
    else:
        lines.append("- 未命中当前规则库中的明显风险。")

    lines.extend(["", "## 政策证据链"])
    if evidence_rows:
        for row in evidence_rows:
            lines.append(
                f"- {row['违规类型']}：{row['证据摘要']}（{row['官方入口']}）"
            )
    else:
        lines.append("- 无命中证据链。")

    lines.extend(["", "## LLM 与规则融合"])
    if fusion_rows:
        for row in fusion_rows:
            lines.append(
                f"- {row['融合状态']}：`{row['AI风险表达']}` -> {row['映射图谱类型']}"
            )
    else:
        lines.append("- 未启用 LLM 或 LLM 未返回标准风险实体。")

    lines.extend(
        [
            "",
            "## 免责声明",
            "本报告用于作品集 Demo 和上架前风险预检，不替代 Amazon 最终审核、法律意见或类目经理判断。",
        ]
    )
    return "\n".join(lines)

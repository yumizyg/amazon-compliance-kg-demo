from __future__ import annotations

from html import escape
from pathlib import Path
from tempfile import NamedTemporaryFile

import networkx as nx
from pyvis.network import Network

from src.localization import action_zh, platform_rule_zh, severity_label, suggestion_zh, violation_type_zh
from src.risk_detector import RiskHit


NODE_COLORS = {
    "AdCopy": "#2563eb",
    "ViolationWord": "#dc2626",
    "ViolationType": "#f97316",
    "PlatformRule": "#7c3aed",
    "PunishmentLevel": "#b91c1c",
    "Suggestion": "#059669",
}


def build_hit_graph(ad_text: str, hits: list[RiskHit]) -> nx.DiGraph:
    graph = nx.DiGraph()
    ad_node = "广告文案"
    graph.add_node(ad_node, label="广告文案", node_type="AdCopy", title=ad_text)

    for hit in hits:
        word_node = f"风险表达::{hit.matched_text}"
        type_node = f"违规类型::{hit.rule.violation_type}"
        rule_node = f"平台规则::{hit.rule.platform_rule}"
        action_node = f"平台动作::{hit.rule.enforcement_action}"
        suggestion_node = f"合规建议::{hit.rule.suggestion}"

        graph.add_node(
            word_node,
            label=hit.matched_text,
            node_type="ViolationWord",
            title=hit.rule.description,
        )
        graph.add_node(type_node, label=violation_type_zh(hit.rule.violation_type), node_type="ViolationType")
        graph.add_node(rule_node, label=platform_rule_zh(hit.rule.platform_rule), node_type="PlatformRule")
        graph.add_node(action_node, label=action_zh(hit.rule.enforcement_action), node_type="PunishmentLevel")
        graph.add_node(
            suggestion_node,
            label="修改建议",
            node_type="Suggestion",
            title=suggestion_zh(hit.rule.violation_type, hit.rule.suggestion),
        )

        graph.add_edge(ad_node, word_node, label="包含")
        graph.add_edge(word_node, type_node, label="属于")
        graph.add_edge(type_node, rule_node, label="违反")
        graph.add_edge(rule_node, action_node, label="对应")
        graph.add_edge(type_node, suggestion_node, label="可通过")

    return graph


def render_graph_html(graph: nx.DiGraph) -> str:
    network = Network(height="520px", width="100%", directed=True, bgcolor="#ffffff")
    network.barnes_hut(gravity=-2500, central_gravity=0.25, spring_length=160)

    for node, attrs in graph.nodes(data=True):
        node_type = attrs.get("node_type", "AdCopy")
        network.add_node(
            node,
            label=attrs.get("label", node),
            title=attrs.get("title", attrs.get("label", node)),
            color=NODE_COLORS.get(node_type, "#64748b"),
            shape="dot" if node_type != "AdCopy" else "box",
            size=22 if node_type == "AdCopy" else 16,
        )

    for source, target, attrs in graph.edges(data=True):
        network.add_edge(source, target, label=attrs.get("label", ""))

    with NamedTemporaryFile("r+", suffix=".html", delete=False, encoding="utf-8") as file:
        temp_path = Path(file.name)
    network.write_html(str(temp_path), notebook=False, open_browser=False)
    html = temp_path.read_text(encoding="utf-8")
    temp_path.unlink(missing_ok=True)
    return html


def render_lineage_html(hits: list[RiskHit]) -> str:
    rows = "\n".join(_lineage_row(hit, index + 1) for index, hit in enumerate(hits))
    return f"""
    <html>
    <head>
      <style>
        body {{
          margin: 0;
          font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
          background: #f8fafc;
          color: #111827;
        }}
        .kg-wrap {{
          padding: 18px;
          border: 1px solid #dbe3ef;
          border-radius: 12px;
          background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        }}
        .kg-head, .kg-row {{
          display: grid;
          grid-template-columns: 1.05fr 1.05fr 1.4fr 1.25fr 1.35fr;
          gap: 12px;
        }}
        .kg-head {{
          padding: 0 6px 10px 6px;
          color: #64748b;
          font-size: 12px;
          font-weight: 700;
          text-transform: uppercase;
          letter-spacing: .04em;
        }}
        .kg-row {{
          align-items: stretch;
          margin: 0 0 14px 0;
        }}
        .node {{
          min-height: 104px;
          border: 1px solid #d8e0eb;
          border-radius: 10px;
          background: #ffffff;
          padding: 12px 13px;
          box-shadow: 0 10px 24px rgba(15, 23, 42, 0.06);
          position: relative;
          overflow: hidden;
        }}
        .node::after {{
          content: "";
          position: absolute;
          top: 50%;
          right: -12px;
          width: 22px;
          height: 2px;
          background: #94a3b8;
        }}
        .node.last::after {{ display: none; }}
        .tag {{
          display: inline-flex;
          align-items: center;
          height: 22px;
          padding: 0 8px;
          border-radius: 999px;
          font-size: 11px;
          font-weight: 700;
          margin-bottom: 8px;
        }}
        .risk {{ background: #fee2e2; color: #991b1b; }}
        .type {{ background: #ffedd5; color: #9a3412; }}
        .rule {{ background: #ede9fe; color: #5b21b6; }}
        .action {{ background: #ffe4e6; color: #9f1239; }}
        .suggestion {{ background: #dcfce7; color: #166534; }}
        .title {{
          font-size: 14px;
          font-weight: 760;
          line-height: 1.35;
          color: #111827;
        }}
        .body {{
          margin-top: 6px;
          font-size: 12px;
          line-height: 1.45;
          color: #475569;
        }}
        .lane {{
          margin: 0 0 7px 2px;
          font-size: 12px;
          color: #64748b;
          font-weight: 650;
        }}
      </style>
    </head>
    <body>
      <div class="kg-wrap">
        <div class="kg-head">
          <div>命中表达</div>
          <div>违规类型</div>
          <div>规则依据</div>
          <div>建议动作</div>
          <div>修改建议</div>
        </div>
        {rows}
      </div>
    </body>
    </html>
    """


def graph_stats(graph: nx.DiGraph) -> dict[str, int]:
    return {"nodes": graph.number_of_nodes(), "edges": graph.number_of_edges()}


def _lineage_row(hit: RiskHit, index: int) -> str:
    return f"""
      <div class="lane">链路 {index}</div>
      <div class="kg-row">
        <div class="node">
          <div class="tag risk">命中表达</div>
          <div class="title">{escape(hit.matched_text)}</div>
          <div class="body">{escape(hit.rule.description)}</div>
        </div>
        <div class="node">
          <div class="tag type">违规类型</div>
          <div class="title">{escape(violation_type_zh(hit.rule.violation_type))}</div>
          <div class="body">英文类型：{escape(hit.rule.violation_type)}<br>风险等级：{escape(severity_label(hit.final_severity))}</div>
        </div>
        <div class="node">
          <div class="tag rule">规则依据</div>
          <div class="title">{escape(platform_rule_zh(hit.rule.platform_rule))}</div>
          <div class="body">{escape(hit.rule.policy_source)}</div>
        </div>
        <div class="node">
          <div class="tag action">建议动作</div>
          <div class="title">{escape(action_zh(hit.rule.enforcement_action))}</div>
        </div>
        <div class="node last">
          <div class="tag suggestion">修改建议</div>
          <div class="title">{escape(suggestion_zh(hit.rule.violation_type, hit.rule.suggestion))}</div>
        </div>
      </div>
    """

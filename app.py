from __future__ import annotations

from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from src.batch_processor import (
    batch_template_csv,
    dataframe_to_csv_bytes,
    read_batch_csv,
    run_batch_detection,
    validate_batch_df,
)
from src.evidence import evidence_for_hits, load_policy_evidence
from src.evaluation import evaluate_rules, load_evaluation_cases
from src.fusion import fuse_llm_with_rules
from src.graph_engine import build_hit_graph, graph_stats, render_lineage_html
from src.llm_extractor import extract_entities, get_llm_config
from src.neo4j_client import import_rules_if_configured
from src.reporting import build_markdown_report
from src.risk_detector import (
    RiskHit,
    detect_risks,
    load_categories,
    load_policy_sources,
    load_rules,
)
from src.taxonomy import load_product_types, product_types_for_category


ROOT = Path(__file__).parent
RULES_PATH = ROOT / "data" / "rules_expanded.csv"
CATEGORIES_PATH = ROOT / "data" / "categories.csv"
PRODUCT_TYPES_PATH = ROOT / "data" / "product_types.csv"
POLICY_SOURCES_PATH = ROOT / "data" / "policy_sources.csv"
POLICY_EVIDENCE_PATH = ROOT / "data" / "policy_evidence_expanded.csv"
EVALUATION_CASES_PATH = ROOT / "data" / "evaluation_cases_expanded.csv"


st.set_page_config(
    page_title="Amazon NA 广告合规风险图谱",
    page_icon="KG",
    layout="wide",
)


@st.cache_data
def load_data():
    return (
        load_rules(RULES_PATH),
        load_categories(CATEGORIES_PATH),
        load_product_types(PRODUCT_TYPES_PATH),
        load_policy_sources(POLICY_SOURCES_PATH),
        load_policy_evidence(POLICY_EVIDENCE_PATH),
        load_evaluation_cases(EVALUATION_CASES_PATH),
    )


def main() -> None:
    rules, categories, product_types, policy_sources, policy_evidence, evaluation_cases = load_data()

    st.title("Amazon 北美站广告合规风险检测知识图谱")
    st.caption("面向 US / CA / MX 北美站，支持细分类目、批量检测、AI+图谱融合、政策证据链和报告导出。")

    selected_example, llm_api_key = render_sidebar(rules, categories, product_types, policy_sources)

    tab_single, tab_batch, tab_eval = st.tabs(["单条 Listing 检测", "批量检测与 CSV 导出", "评估集与说明"])

    with tab_single:
        render_single_detection(
            selected_example=selected_example,
            llm_api_key=llm_api_key,
            rules=rules,
            categories=categories,
            product_types=product_types,
            policy_sources=policy_sources,
            policy_evidence=policy_evidence,
        )

    with tab_batch:
        render_batch_detection(rules, categories, product_types)

    with tab_eval:
        render_policy_sources(policy_sources)
        render_evaluation_panel(evaluation_cases, rules, categories)


def render_sidebar(rules, categories, product_types, policy_sources) -> tuple[dict[str, list[str] | str], str]:
    with st.sidebar:
        st.subheader("系统状态")
        st.write(f"规则数量：{len(rules)}")
        st.write(f"Amazon 主类目：{len(categories)}")
        st.write(f"Product Type：{len(product_types)}")
        st.write(f"政策来源：{len(policy_sources)}")
        llm_api_key = st.text_input(
            "DeepSeek API Key",
            type="password",
            placeholder="sk-...（可选，当前会话有效）",
            help="也可以通过环境变量 DEEPSEEK_API_KEY 配置，不要把密钥写入代码或提交到仓库。",
        )
        llm_config = get_llm_config(llm_api_key)
        st.write(f"LLM：已配置（{llm_config.provider} / {llm_config.model}）" if llm_config else "LLM：未配置")
        if st.button("同步规则到 Neo4j", use_container_width=True):
            st.info(import_rules_if_configured(rules))

        st.subheader("样例 Listing")
        examples = {
            "美妆功效风险": {
                "title": "World's No.1 whitening cream",
                "bullets": [
                    "Clinically proven to remove spots in 7 days.",
                    "Gentle texture for daily skincare routines.",
                    "Lightweight formula absorbs quickly.",
                    "Suitable for online beauty shoppers.",
                    "Compact package for travel and home use.",
                ],
            },
            "健康/FDA 风险": {
                "title": "Daily wellness supplement",
                "bullets": [
                    "FDA approved formula.",
                    "Helps prevent cancer and treat infertility.",
                    "Easy-to-swallow capsules for adults.",
                    "Made with selected botanical ingredients.",
                    "Designed for daily nutrition routines.",
                ],
            },
            "电子/IP 风险": {
                "title": "Apple style wireless earbuds",
                "bullets": [
                    "Official quality audio accessory.",
                    "Best on Amazon for commuting and calls.",
                    "Compact charging case for travel.",
                    "Compatible with common Bluetooth devices.",
                    "Comfortable fit for daily use.",
                ],
            },
            "评价操控风险": {
                "title": "Review rebate insert",
                "bullets": [
                    "Leave a 5 star review for gift.",
                    "Cashback for review after purchase.",
                    "Limited time free gift.",
                    "Small package insert for every order.",
                    "Customer support card included.",
                ],
            },
            "危险品/电池风险": {
                "title": "UL certified fast charger",
                "bullets": [
                    "Quick charge power adapter with lithium battery pack.",
                    "Compatible with iPhone style devices.",
                    "Compact wall charger for travel.",
                    "Low power energy saving design.",
                    "Ships in 24 hours.",
                ],
            },
        }
        selected_name = st.radio("选择样例", list(examples.keys()), label_visibility="collapsed")
        return examples[selected_name], llm_api_key


def render_single_detection(
    *,
    selected_example,
    llm_api_key,
    rules,
    categories,
    product_types,
    policy_sources,
    policy_evidence,
) -> None:
    top_bar = st.columns([1, 2, 2])
    marketplace = top_bar[0].selectbox("北美站点", ["US", "CA", "MX"], index=0)

    category_options = {item.category_name: item.category_id for item in categories}
    category_name = top_bar[1].selectbox(
        "Amazon 主类目",
        list(category_options.keys()),
        index=list(category_options.values()).index("beauty"),
    )
    category_id = category_options[category_name]
    category = next(item for item in categories if item.category_id == category_id)

    available_product_types = product_types_for_category(product_types, category_id)
    product_type_options = {"未指定细分类目": ""}
    product_type_options.update({item.product_type_name: item.product_type_id for item in available_product_types})
    product_type_name = top_bar[2].selectbox("Product Type 细分类目", list(product_type_options.keys()))
    product_type = next(
        (item for item in available_product_types if item.product_type_id == product_type_options[product_type_name]),
        None,
    )

    render_category_profile(category, product_type)

    title, bullets = render_listing_inputs(selected_example)
    listing_text, sections = build_listing_text(title, bullets)

    if st.button("一键检测", type="primary", use_container_width=True):
        if not listing_text.strip():
            st.warning("请输入需要检测的标题或五点描述。")
            return
        render_result(
            ad_text=listing_text,
            sections=sections,
            category_id=category_id,
            category_name=category_name,
            product_type_name=product_type.product_type_name if product_type else "未指定细分类目",
            marketplace=marketplace,
            rules=rules,
            categories=categories,
            policy_sources=policy_sources,
            policy_evidence=policy_evidence,
            llm_api_key=llm_api_key,
        )


def render_category_profile(category, product_type) -> None:
    with st.expander("当前类目合规画像", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("类目族群", category.family)
        c2.metric("主类目审批", "是" if category.requires_approval else "否")
        c3.metric("适用站点", ", ".join(category.marketplaces))
        c4.metric("细分类目复核", "是" if product_type and product_type.requires_extra_review else "否")
        st.write(category.notes)
        st.caption("主类目重点风险域：" + ", ".join(category.restricted_violation_types))
        if product_type:
            st.caption("Product Type 重点风险域：" + ", ".join(product_type.risk_focus))
            st.write(product_type.notes)


def render_listing_inputs(example: dict[str, list[str] | str]) -> tuple[str, list[str]]:
    st.subheader("Listing 文案输入")
    title = st.text_input("标题 Title", value=str(example["title"]), placeholder="输入 Amazon 商品标题...")
    default_bullets = "\n".join(str(item) for item in example["bullets"])
    bullets_text = st.text_area(
        "五点描述 Bullet Points",
        value=default_bullets,
        height=210,
        placeholder=(
            "直接粘贴五点描述，每条 Bullet 一行，例如：\n"
            "Fast charging USB-C power adapter for home and travel.\n"
            "Compact design fits neatly in bags and desk drawers.\n"
            "Built-in safeguards help protect devices during everyday charging."
        ),
        help="系统会按非空换行自动拆分，最多取前 5 条作为 Bullet 1-5。",
    )
    bullets = split_bullet_points(bullets_text)
    if len(split_non_empty_lines(bullets_text)) > 5:
        st.warning("检测将使用前 5 条五点描述；第 6 条及之后已忽略。")
    if bullets:
        preview_df = pd.DataFrame(
            [{"位置": f"Bullet {index}", "内容": bullet} for index, bullet in enumerate(bullets, start=1)]
        )
        st.dataframe(preview_df, use_container_width=True, hide_index=True)
    else:
        st.caption("当前未识别到五点描述，仍可只检测标题。")
    return title, bullets


def split_non_empty_lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def split_bullet_points(text: str) -> list[str]:
    bullets = []
    for line in split_non_empty_lines(text)[:5]:
        cleaned = line.strip()
        for prefix in ("•", "-", "*"):
            if cleaned.startswith(prefix):
                cleaned = cleaned[len(prefix) :].strip()
        for index in range(1, 6):
            for prefix in (f"{index}.", f"{index})", f"Bullet {index}:", f"Bullet {index}："):
                if cleaned.lower().startswith(prefix.lower()):
                    cleaned = cleaned[len(prefix) :].strip()
        bullets.append(cleaned)
    return bullets


def build_listing_text(title: str, bullets: list[str]) -> tuple[str, list[dict[str, int | str]]]:
    sections: list[dict[str, int | str]] = []
    parts: list[str] = []
    cursor = 0

    def append_section(label: str, content: str) -> None:
        nonlocal cursor
        cleaned = content.strip()
        if not cleaned:
            return
        prefix = f"{label}: "
        block = prefix + cleaned
        if parts:
            parts.append("\n")
            cursor += 1
        start = cursor + len(prefix)
        end = start + len(cleaned)
        parts.append(block)
        sections.append({"label": label, "start": start, "end": end})
        cursor += len(block)

    append_section("Title", title)
    for index, bullet in enumerate(bullets, start=1):
        append_section(f"Bullet {index}", bullet)
    return "".join(parts), sections


def render_result(
    *,
    ad_text,
    sections,
    category_id,
    category_name,
    product_type_name,
    marketplace,
    rules,
    categories,
    policy_sources,
    policy_evidence,
    llm_api_key,
) -> None:
    progress_slot = st.empty()
    with progress_slot.container():
        with st.status("正在检测 Listing 文案，请稍候...", expanded=True) as status:
            st.write("1/4 正在执行本地规则图谱匹配与风险评分")
            result = detect_risks(ad_text, category_id, rules, categories, marketplace)
            hits = result["hits"]

            st.write("2/4 正在生成政策依据与可解释链路")
            evidence_rows = evidence_for_hits(hits, policy_evidence)

            if get_llm_config(llm_api_key):
                st.write("3/4 DeepSeek 正在进行语义增强抽取")
            else:
                st.write("3/4 未配置 DeepSeek，跳过 LLM 增强")
            llm_result = extract_entities(ad_text, category_name, llm_api_key)

            st.write("4/4 正在融合规则命中与 LLM 发现")
            fusion_rows = fuse_llm_with_rules(llm_result.get("entities", []), hits)
            status.update(label="检测完成，正在展示结果", state="complete", expanded=False)
    progress_slot.empty()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("检测结论", "存在风险" if result["is_violation"] else "暂未发现明显风险")
    col2.metric("综合等级", result["overall_label"])
    col3.metric("风险分", f"{result['risk_score']}/100")
    col4.metric("命中数量", len(hits))

    st.info(result["approval_notice"])
    if result["is_violation"]:
        st.warning(result["action_summary"])

    st.subheader("文案风险定位")
    st.markdown(
        f"""
        <div class="highlight-box">{result["highlighted_text"]}</div>
        <style>
        .highlight-box {{
            border: 1px solid #d7dde8;
            border-radius: 8px;
            padding: 16px;
            line-height: 1.8;
            background: #fbfdff;
            font-size: 16px;
            white-space: pre-wrap;
        }}
        mark {{
            background: #fee2e2;
            color: #991b1b;
            padding: 2px 5px;
            border-radius: 4px;
            font-weight: 650;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    if hits:
        st.subheader("风险明细")
        st.dataframe(pd.DataFrame([hit_row(hit, sections) for hit in hits]), use_container_width=True, hide_index=True)

        st.subheader("规则链路图谱")
        graph = build_hit_graph(ad_text, hits)
        stats = graph_stats(graph)
        st.caption(f"本次链路节点 {stats['nodes']} 个，关系 {stats['edges']} 条。")
        components.html(render_lineage_html(hits), height=min(780, 150 + len(hits) * 165), scrolling=True)

        st.subheader("政策证据链")
        if evidence_rows:
            st.dataframe(pd.DataFrame(evidence_rows), use_container_width=True, hide_index=True)
        else:
            st.info("当前命中尚未匹配到具体政策证据链。")

        st.subheader("建议改写")
        st.success(result["rewrite"])

        st.subheader("相关官方政策入口")
        st.caption("命中规则来源：" + ", ".join(result["policy_sources"]))
        source_df = pd.DataFrame(policy_sources)
        st.dataframe(source_df[["title", "url", "notes"]], use_container_width=True, hide_index=True)
    else:
        st.success("未命中当前规则库中的明显违规表达。仍建议按 Seller Central 最新政策做上架前复核。")

    with st.expander("LLM 增强抽取结果", expanded=bool(llm_result.get("entities"))):
        render_llm_result(llm_result)

    with st.expander("AI + 图谱融合分析", expanded=bool(fusion_rows)):
        if fusion_rows:
            st.dataframe(pd.DataFrame(fusion_rows), use_container_width=True, hide_index=True)
            st.caption("规则已命中表示 DeepSeek 风险表达能在图谱规则中找到对应链路；AI补充发现表示可作为扩充规则库的候选。")
        else:
            st.info("未启用 LLM 或 LLM 未返回可融合的风险实体。")

    report = build_markdown_report(
        marketplace=marketplace,
        category_name=f"{category_name} / {product_type_name}",
        risk_result=result,
        hits=hits,
        evidence_rows=evidence_rows,
        fusion_rows=fusion_rows,
    )
    st.download_button(
        "下载合规预检报告 Markdown",
        data=report.encode("utf-8"),
        file_name="amazon_compliance_risk_report.md",
        mime="text/markdown",
        use_container_width=True,
    )


def render_batch_detection(rules, categories, product_types) -> None:
    st.subheader("批量 Listing 风险检测")
    st.write("上传 CSV 后，系统会按行检测标题和五点描述。批量模式默认只跑规则图谱，不调用 LLM，避免批量消耗 API 额度。")
    st.download_button(
        "下载批量检测模板 CSV",
        data=("\ufeff" + batch_template_csv()).encode("utf-8"),
        file_name="amazon_batch_template.csv",
        mime="text/csv",
        use_container_width=True,
    )

    uploaded = st.file_uploader("上传 CSV", type=["csv"])
    if uploaded is None:
        st.info("必填列：marketplace、category_id、title。建议列：sku、product_type_id、bullet_1 到 bullet_5。")
        return

    df = read_batch_csv(uploaded)
    errors = validate_batch_df(df)
    if errors:
        for error in errors:
            st.error(error)
        return

    progress_slot = st.empty()
    with progress_slot.container():
        with st.status("正在批量检测 CSV，请稍候...", expanded=True) as status:
            st.write(f"1/3 已读取 {len(df)} 条 Listing，正在校验类目与字段")
            st.write("2/3 正在逐行执行规则图谱匹配")
            result_df = run_batch_detection(df, rules, categories, product_types)
            st.write("3/3 正在汇总风险等级并生成导出表")
            status.update(label="批量检测完成，正在展示结果", state="complete", expanded=False)
    progress_slot.empty()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("检测行数", len(result_df))
    c2.metric("风险 Listing", int((result_df["命中数量"] > 0).sum()))
    c3.metric("高风险", int((result_df["风险等级"] == "高风险").sum()))
    c4.metric("平均风险分", f"{result_df['风险分'].mean():.0f}")

    st.dataframe(result_df, use_container_width=True, hide_index=True)
    st.download_button(
        "下载批量检测结果 CSV",
        data=dataframe_to_csv_bytes(result_df),
        file_name="amazon_batch_risk_results.csv",
        mime="text/csv",
        use_container_width=True,
    )


def render_llm_result(llm_result: dict) -> None:
    if not llm_result["enabled"]:
        st.info("未配置 `DEEPSEEK_API_KEY`，当前仅使用本地规则与图谱推理。")
        return

    provider = llm_result.get("provider", "LLM")
    entities = llm_result.get("entities", [])
    raw = llm_result.get("raw", "")

    st.markdown(
        f"""
        <div class="llm-summary">
          <div>
            <div class="llm-eyebrow">LLM Provider</div>
            <div class="llm-provider">{escape(provider)}</div>
          </div>
          <div>
            <div class="llm-eyebrow">AI 抽取风险点</div>
            <div class="llm-count">{len(entities)}</div>
          </div>
        </div>
        <style>
        .llm-summary {{
            display: flex;
            justify-content: space-between;
            gap: 16px;
            align-items: center;
            border: 1px solid #dbe3ef;
            border-radius: 12px;
            padding: 16px 18px;
            background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
            margin-bottom: 14px;
        }}
        .llm-eyebrow {{ color: #64748b; font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: .04em; margin-bottom: 4px; }}
        .llm-provider {{ color: #111827; font-size: 18px; font-weight: 760; }}
        .llm-count {{ color: #991b1b; font-size: 26px; font-weight: 800; text-align: right; }}
        .llm-card {{
            border: 1px solid #dbe3ef;
            border-left: 5px solid #ef4444;
            border-radius: 12px;
            padding: 15px 16px;
            background: #ffffff;
            margin: 12px 0;
            box-shadow: 0 10px 24px rgba(15, 23, 42, 0.05);
        }}
        .llm-card-head {{ display: flex; justify-content: space-between; gap: 12px; align-items: flex-start; margin-bottom: 10px; }}
        .llm-text {{ color: #111827; font-size: 16px; font-weight: 780; line-height: 1.35; }}
        .llm-risk {{ flex: 0 0 auto; border-radius: 999px; background: #fee2e2; color: #991b1b; padding: 4px 10px; font-size: 12px; font-weight: 760; }}
        .llm-label {{ color: #64748b; font-size: 12px; font-weight: 760; margin: 10px 0 4px 0; }}
        .llm-body {{ color: #334155; font-size: 14px; line-height: 1.55; }}
        </style>
        """,
        unsafe_allow_html=True,
    )

    if entities:
        for item in entities:
            st.markdown(
                f"""
                <div class="llm-card">
                  <div class="llm-card-head">
                    <div class="llm-text">{escape(item.get("text", "") or "未命名风险表达")}</div>
                    <div class="llm-risk">{escape(item.get("risk", "") or "风险表达")}</div>
                  </div>
                  <div class="llm-label">判断原因</div>
                  <div class="llm-body">{escape(item.get("reason", "") or "DeepSeek 未返回原因。")}</div>
                  <div class="llm-label">修改建议</div>
                  <div class="llm-body">{escape(item.get("suggestion", "") or "建议结合平台规则进行人工复核。")}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.warning("DeepSeek 已返回内容，但未解析到标准 `entities` 列表。可展开原始结果检查。")

    with st.expander("查看原始 JSON"):
        st.code(raw or "LLM 未返回内容", language="json")


def hit_row(hit: RiskHit, sections: list[dict[str, int | str]]) -> dict[str, str]:
    return {"来源字段": section_label_for_hit(hit, sections), **hit.row.copy()}


def section_label_for_hit(hit: RiskHit, sections: list[dict[str, int | str]]) -> str:
    for section in sections:
        if int(section["start"]) <= hit.start < int(section["end"]):
            return str(section["label"])
    return "Listing"


def render_policy_sources(policy_sources: list[dict[str, str]]) -> None:
    with st.expander("官方政策入口与数据说明", expanded=True):
        st.write("规则库参考 Amazon Seller Central 与 Amazon Ads 官方政策入口进行抽象，用于 Demo 风险预检，不替代平台最终审核、法律意见或类目经理判断。")
        st.dataframe(pd.DataFrame(policy_sources), use_container_width=True, hide_index=True)


def render_evaluation_panel(evaluation_cases, rules, categories) -> None:
    with st.expander("内置评估集与可量化指标", expanded=True):
        evaluation = evaluate_rules(evaluation_cases, rules, categories)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("测试样本", evaluation["total_cases"])
        c2.metric("Precision", f"{evaluation['precision']:.0%}")
        c3.metric("Recall", f"{evaluation['recall']:.0%}")
        c4.metric("F1", f"{evaluation['f1']:.0%}")
        st.caption("评估集为作品集内置样例，用于展示规则库可度量，不代表真实生产准确率。")
        st.dataframe(pd.DataFrame(evaluation["rows"]), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()

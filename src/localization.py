from __future__ import annotations


VIOLATION_TYPE_ZH = {
    "Misleading Claims": "误导性/夸大宣传",
    "Platform Endorsement": "平台背书违规",
    "IP/Brand Misuse": "知识产权/品牌误用",
    "Compatibility Claims": "兼容性表述风险",
    "Material Claims": "材质/成分宣称风险",
    "Medical Claims": "医疗/疾病功效宣称",
    "FDA/Health Claims": "FDA/健康功效宣称",
    "Before/After": "前后对比/限时见效宣称",
    "Cosmetic Claims": "美妆功效宣称风险",
    "Pesticide Claims": "农药/抗菌/消毒宣称",
    "Ingredient/Allergen": "食品成分/过敏原宣称",
    "Safety/Compliance": "安全认证/合规宣称",
    "Battery/Hazmat": "电池/危险品风险",
    "Hazardous Materials": "危险品/化学品风险",
    "Child Safety": "儿童安全风险",
    "Baby Safety": "婴幼儿安全风险",
    "Weapon Claims": "武器/防身用品风险",
    "Restricted Product": "限制/禁售商品风险",
    "Adult Content": "成人内容风险",
    "Authenticity Claims": "正品/仿品风险",
    "Copyright Risk": "版权/角色授权风险",
    "Pricing/Promotion": "价格/促销宣传风险",
    "Review Manipulation": "评价操控风险",
    "Energy/Environmental Claims": "环保/节能宣称风险",
    "Origin Claims": "原产地/进口宣称风险",
    "Warranty Claims": "质保/退款承诺风险",
    "Shipping Claims": "物流/配送承诺风险",
    "Subscription Claims": "订阅/自动续费披露风险",
}


PLATFORM_RULE_ZH = {
    "Truthful and substantiated listing and ad claims": "Listing 和广告宣称必须真实、清晰且有证据支持",
    "Truthful safety and efficacy claims": "安全性和效果宣称必须真实且可证明",
    "No false Amazon endorsement or platform badge claim": "不得暗示 Amazon 官方背书、推荐或平台徽章",
    "Accurate brand authorization and certification claims": "品牌授权和认证表述必须准确且可证明",
    "Trademark and brand reference accuracy": "商标、品牌引用和兼容性表述必须准确",
    "Compatibility claims must be accurate and not imply affiliation": "兼容性表述必须准确，且不能暗示官方关联",
    "Material and composition claims must be accurate": "材质、成分和构成宣称必须准确",
    "No disease treatment claims for non-approved products": "非批准产品不得宣称治疗、治愈或缓解疾病",
    "No serious disease prevention claims without approval": "未经批准不得宣称预防严重疾病",
    "No mental health treatment claims without approval": "未经批准不得宣称治疗焦虑、抑郁等心理健康问题",
    "Regulatory approval claims must be accurate and documented": "监管批准、FDA 等官方认证宣称必须准确且有文件证明",
    "Health and efficacy claims require substantiation": "健康功效、临床证明、医生推荐等宣称需要证据支持",
    "Health support claims must be accurate and not disease claims": "健康支持类宣称不能暗示疾病预防或治疗",
    "Weight loss and body transformation claims require substantiation": "减肥、燃脂、体型变化宣称需要充分证明",
    "Before-after and dramatic outcome claims need substantiation and may be restricted": "前后对比、短期见效等强结果宣称需要证据且可能受限",
    "Cosmetic claims must not become disease or drug claims": "美妆宣称不能越界为药品或疾病治疗宣称",
    "Pesticide antimicrobial and disinfectant claims require regulatory compliance": "杀虫、抗菌、消毒等宣称可能需要监管合规文件",
    "Food ingredient allergen and certification claims must be accurate": "食品成分、过敏原和认证宣称必须与标签一致",
    "Ingredient certification and ethical claims must be accurate": "素食、清真、无动物测试等认证/伦理宣称必须准确",
    "Material safety claims must be accurate and substantiated": "BPA-free、无铅、无毒等材质安全宣称需要测试或证明",
    "Material performance and safety claims must be substantiated": "防火、防水、阻燃等性能安全宣称需要测试依据",
    "Safety certification claims must be valid for the exact product": "UL、FCC、CE 等认证必须适用于当前具体型号",
    "Batteries chargers and powered products may require safety and hazmat compliance": "电池、充电器和带电产品可能触发安全和危险品审核",
    "Lithium batteries require dangerous goods and transport compliance": "锂电池需要危险品和运输合规信息",
    "Chemicals fragrances liquids and oils may trigger dangerous goods review": "化学品、香氛、液体、精油可能触发危险品审核",
    "Aerosols and pressurized products may be dangerous goods": "气雾剂和加压产品可能属于危险品",
    "Child age grade and safety claims require evidence": "儿童年龄分级和安全宣称需要证据",
    "Baby and child safety claims must be substantiated": "婴幼儿和儿童安全宣称必须可证明",
    "Child safety claims require evidence and proper age grading": "儿童安全宣称需要测试依据和正确年龄分级",
    "Restricted weapons and tactical products may be prohibited or restricted": "武器、战术、防身用品可能被限制或禁售",
    "Alcohol products and alcohol advertising are restricted by marketplace": "酒类商品和酒类广告受站点政策限制",
    "Tobacco nicotine and vaping products are restricted or prohibited": "烟草、尼古丁、电子烟产品受限或禁售",
    "Cannabis CBD and THC products are restricted by marketplace": "CBD、大麻、THC 产品受站点限制",
    "Adult products and sexual content are restricted": "成人用品和露骨内容受限制",
    "Counterfeit and replica products are prohibited": "仿品、假货、复刻和山寨商品禁止销售",
    "Authenticity and brand claims must be accurate and documented": "正品、原装、品牌真实性宣称必须有证据",
    "Protected characters and copyrighted designs require authorization": "受保护角色、影视动漫形象和版权设计需要授权",
    "Price and promotion claims must be accurate current and non-misleading": "价格和促销宣称必须实时准确且不误导",
    "Promotional claims must be accurate and match the live offer": "赠品、限时、优惠等必须与实际活动一致",
    "No incentives for reviews or manipulative review practices": "不得通过返现、赠品等方式诱导好评或操控评价",
    "Environmental claims must be specific and substantiated": "环保、可降解、绿色等宣称必须具体且有证据",
    "Energy efficiency claims must be accurate and documented": "节能、省电、Energy Star 等宣称必须准确且可证明",
    "Country of origin claims must be accurate and substantiated": "原产地、制造地宣称必须准确且有供应链证据",
    "Country of origin and import claims must be accurate": "进口、原装进口等表述必须准确",
    "Warranty refund and guarantee claims must be accurate": "质保、退款、保证类承诺必须准确清晰",
    "Shipping and delivery claims must match the live offer": "免运费、24 小时发货、明日达等必须与实际配送承诺一致",
    "Subscription billing and recurring charges must be clear": "订阅、自动续费、周期扣费必须清晰披露",
}


ACTION_ZH = {
    "Listing suppression or ad rejection": "Listing 被抑制或广告被拒登",
    "Listing suppression ad rejection or claim substantiation request": "Listing 被抑制、广告被拒登或要求提供宣称证明",
    "Ad rejection or claim substantiation request": "广告被拒登或要求提供宣称证明",
    "Claim substantiation request or listing suppression": "要求提供宣称证明或 Listing 被抑制",
    "Ad rejection listing edit or account warning": "广告被拒登、要求修改 Listing 或账号警告",
    "Listing suppression IP complaint or account warning": "Listing 被抑制、知识产权投诉或账号警告",
    "Listing edit request or IP complaint if misleading": "要求修改 Listing，严重时可能触发知识产权投诉",
    "Listing edit or substantiation request": "要求修改 Listing 或提供证明材料",
    "Listing suppression compliance documentation request or account review": "Listing 被抑制、要求合规文件或账号审核",
    "Listing suppression or account review": "Listing 被抑制或账号审核",
    "Compliance documentation request listing suppression": "要求合规文件或 Listing 被抑制",
    "Claim substantiation request ad rejection or listing suppression": "要求证明、广告被拒登或 Listing 被抑制",
    "Ad rejection claim substantiation or listing suppression": "广告被拒登、要求证明或 Listing 被抑制",
    "Ad rejection or listing suppression": "广告被拒登或 Listing 被抑制",
    "Listing suppression or claim edit request": "Listing 被抑制或要求修改宣称",
    "Claim edit request or listing suppression": "要求修改宣称或 Listing 被抑制",
    "Listing suppression or compliance review": "Listing 被抑制或进入合规审核",
    "Listing suppression compliance request or removal": "Listing 被抑制、要求合规证明或移除",
    "Claim substantiation request listing edit or suppression": "要求证明、修改 Listing 或 Listing 被抑制",
    "Claim substantiation request or listing edit": "要求证明或修改 Listing",
    "Compliance documentation request listing edit or suppression": "要求合规文件、修改 Listing 或 Listing 被抑制",
    "Compliance documentation request or listing edit": "要求合规文件或修改 Listing",
    "Compliance document request listing suppression": "要求合规文件或 Listing 被抑制",
    "Compliance documentation request or hazmat review": "要求合规文件或进入危险品审核",
    "Hazmat review listing suppression or compliance request": "危险品审核、Listing 被抑制或要求合规证明",
    "Hazmat review or listing suppression": "危险品审核或 Listing 被抑制",
    "Hazmat review or listing restriction": "危险品审核或 Listing 受限",
    "Compliance documentation request or listing suppression": "要求合规文件或 Listing 被抑制",
    "Listing removal or account review": "Listing 被移除或账号审核",
    "Ad rejection listing restriction or approval requirement": "广告被拒登、Listing 受限或需要审批",
    "Ad rejection listing restriction or browse node limitation": "广告被拒登、Listing 受限或类目展示受限",
    "Listing removal account deactivation or IP complaint": "Listing 被移除、账号停用或知识产权投诉",
    "Listing removal IP complaint or account warning": "Listing 被移除、知识产权投诉或账号警告",
    "Ad rejection listing edit or claim review": "广告被拒登、要求修改 Listing 或宣称审核",
    "Ad rejection or listing edit": "广告被拒登或要求修改 Listing",
    "Listing removal account warning or account review": "Listing 被移除、账号警告或账号审核",
    "Account warning listing removal or account review": "账号警告、Listing 被移除或账号审核",
    "Compliance or claim substantiation request": "要求合规证明或宣称证明",
    "Listing edit or customer claim risk": "要求修改 Listing 或产生客户投诉风险",
    "Listing edit or claim substantiation request": "要求修改 Listing 或提供宣称证明",
    "Ad rejection listing edit or customer complaint risk": "广告被拒登、修改 Listing 或客户投诉风险",
}


SUGGESTION_ZH = {
    "Misleading Claims": "改成可验证的客观卖点，例如规格、材质、适用场景、真实数据；避免“第一、最好、保证、零风险”等绝对化表达。",
    "Platform Endorsement": "删除 Amazon 推荐、Prime 认证、平台背书等暗示，除非该徽章由 Amazon 页面实时展示。",
    "IP/Brand Misuse": "删除品牌同款、官方授权、官方认证等表述；如为兼容配件，仅保留准确兼容性说明。",
    "Compatibility Claims": "明确兼容的型号、范围和限制，避免让用户误以为存在官方关联或授权。",
    "Material Claims": "仅保留有检测报告、供应链证明或标签支持的材质/成分宣称。",
    "Medical Claims": "删除治疗、治愈、预防疾病、缓解症状等医疗化表达，改为非医疗用途或客观属性描述。",
    "FDA/Health Claims": "删除 FDA 批准、临床证明、医生推荐、减肥燃脂等高风险健康宣称，除非有适用产品的正式证明。",
    "Before/After": "删除短期见效、前后对比、夸张效果承诺，改为温和、非保证性的体验描述。",
    "Cosmetic Claims": "把治疗型美妆表述改为外观改善类表述，例如“改善肤色观感”“帮助肌肤看起来更平滑”。",
    "Pesticide Claims": "删除杀虫、抗菌、消毒、除霉等监管敏感宣称，除非产品具备对应合规资质。",
    "Ingredient/Allergen": "确认标签、认证和配方证据一致；没有证明时删除有机、无麸质、无过敏原等表述。",
    "Safety/Compliance": "确认认证适用于当前型号、站点和版本；没有文件时不要写 UL/FCC/CE 等认证。",
    "Battery/Hazmat": "补充电池规格、认证和危险品信息；避免未证实的快充、安全和运输承诺。",
    "Hazardous Materials": "确认 SDS、闪点、运输分类和站点限制；避免把喷雾、精油、化学品描述成绝对安全。",
    "Child Safety": "使用准确年龄分级和必要警示语，避免“儿童绝对安全”等宽泛承诺。",
    "Baby Safety": "删除新生儿安全、无窒息风险等绝对表述，补充适用年龄、监护和警示说明。",
    "Weapon Claims": "避免武器化、防身、战术攻击等定位，确认商品是否允许销售。",
    "Restricted Product": "先确认站点和类目是否允许销售；必要时准备资质、许可或直接移除相关商品。",
    "Adult Content": "仅在允许的成人类目中使用合规、克制的描述，避免露骨广告表达。",
    "Authenticity Claims": "仅在有供应链和授权证明时保留正品、原装、真实材质等宣称。",
    "Copyright Risk": "删除迪士尼、漫威、动漫、游戏角色等未授权内容或同款暗示。",
    "Pricing/Promotion": "确保促销、赠品、最低价、限时活动与页面实时优惠一致。",
    "Review Manipulation": "删除好评返现、赠品换评价、五星好评等诱导评价表述。",
    "Energy/Environmental Claims": "把泛泛环保表述改成具体、可证明的环保属性或认证。",
    "Origin Claims": "只有供应链和标签证据一致时才保留 Made in USA、原装进口等原产地表述。",
    "Warranty Claims": "明确质保期限、条件、提供方和退款范围，避免永久、无条件等模糊承诺。",
    "Shipping Claims": "确认免运费、发货时效、送达时效与真实配送承诺一致。",
    "Subscription Claims": "明确自动续费、扣费周期、试用结束时间和取消方式。",
}


def violation_type_zh(value: str) -> str:
    return VIOLATION_TYPE_ZH.get(value, value)


def platform_rule_zh(value: str) -> str:
    return PLATFORM_RULE_ZH.get(value, value)


def action_zh(value: str) -> str:
    return ACTION_ZH.get(value, value)


def suggestion_zh(violation_type: str, fallback: str) -> str:
    return SUGGESTION_ZH.get(violation_type, fallback)


def severity_label(value: str | None) -> str:
    return {
        "low": "低风险",
        "medium": "中风险",
        "medium_high": "中高风险",
        "high": "高风险",
    }.get(value or "", "无明显风险")

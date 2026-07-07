# Amazon 北美站广告合规风险检测知识图谱 Demo

这是一个面向简历作品集的企业 AI / 风控 / 合规项目 Demo。系统输入 Amazon 北美站 Listing 标题、五点描述或广告文案后，基于本地规则库、商品类目限制和知识图谱链路，检测虚假宣传、医疗功效宣称、品牌侵权暗示、平台背书、危险品、儿童安全、评价操控等风险，并输出可解释的政策依据和修改建议。

## 项目亮点

- 面向 Amazon 北美站 `US / CA / MX`。
- 支持 Amazon 常见主类目与 Product Type 细分类目画像。
- 支持标题与五点描述结构化输入，五点可一次粘贴并按换行自动拆分。
- 规则链路为：`Listing 文案 -> 风险表达 -> 违规类型 -> 平台规则 -> 平台动作 -> 合规建议`。
- 默认离线可运行，不依赖 LLM 或 Neo4j。
- 可选接入 DeepSeek 做语义增强抽取，用于发现隐晦风险表达。
- 支持批量 CSV 检测与中文字段结果导出。
- 内置小型评估集，展示 Precision / Recall / F1，便于说明规则库效果。
- 支持下载 Markdown 合规预检报告。

## 技术栈

- Python
- Streamlit
- Pandas
- NetworkX / PyVis
- DeepSeek API，可选
- Neo4j，可选

## 本地运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

打开 Streamlit 提供的本地地址后，即可进入检测工作台。

## Streamlit Community Cloud 部署

推荐使用 Streamlit Community Cloud 部署本项目，因为它原生支持 Streamlit 应用，比 Netlify 更适合这个 Demo。

部署步骤：

1. 将本项目上传到 GitHub。
2. 打开 Streamlit Community Cloud。
3. New app。
4. 选择 GitHub 仓库。
5. Main file path 填：

```text
app.py
```

6. 点击 Deploy。

部署后会得到类似下面的公开访问地址：

```text
https://your-app-name.streamlit.app
```

## DeepSeek 配置

本地运行时可以使用环境变量：

```bash
set DEEPSEEK_API_KEY=your_deepseek_api_key
set DEEPSEEK_API_ENDPOINT=https://api.deepseek.com
set DEEPSEEK_MODEL=deepseek-v4-flash
streamlit run app.py
```

在 Streamlit Community Cloud 中，请进入 App 的 Settings -> Secrets，填入：

```toml
DEEPSEEK_API_KEY = "your_deepseek_api_key"
DEEPSEEK_API_ENDPOINT = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-v4-flash"
```

不要把真实 API Key 提交到 GitHub。

## Neo4j 可选配置

如果你想展示企业级图数据库扩展能力，可以在本地配置 Neo4j：

```bash
set NEO4J_URI=bolt://localhost:7687
set NEO4J_USER=neo4j
set NEO4J_PASSWORD=your_password
streamlit run app.py
```

进入页面后点击侧边栏的“同步规则到 Neo4j”。

## 批量检测 CSV

页面提供模板下载。推荐字段：

```csv
sku,marketplace,category_id,product_type_id,title,bullet_1,bullet_2,bullet_3,bullet_4,bullet_5
```

批量检测默认只运行本地规则图谱，不调用 DeepSeek，避免批量消耗 API 额度。结果可导出 CSV，包含风险等级、风险分、命中表达、违规类型、平台动作和修改建议。

## 数据说明

当前规则库是面向作品集 Demo 的模拟规则样例，不替代法律意见、平台最终审核或类目经理判断。真实生产系统应接入 Seller Central 最新政策、品牌授权数据、合规证书、ASIN 历史处罚、广告审核日志和人工复核闭环。

## 面试讲解话术

这个项目模拟 Amazon 北美站 Listing 和广告文案的上架前合规预检。传统关键词系统只能判断有没有命中词，但企业风控更关心为什么违规、违反哪类平台规则、可能触发什么平台动作、应该如何修改。

所以我把规则抽象成知识图谱节点和关系，让每次检测都能回溯完整链路。系统采用规则优先架构，保证离线稳定演示；LLM 是增强层，用于抽取隐晦表达；Neo4j 是可选图数据库层，用于体现企业级可扩展存储。这种设计兼顾 Demo 稳定性和企业落地思路。

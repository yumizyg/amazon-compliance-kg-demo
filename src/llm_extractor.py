from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from urllib.parse import urlparse

import requests
from requests import RequestException


DEEPSEEK_ENDPOINT = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-v4-flash"


@dataclass(frozen=True)
class LLMConfig:
    provider: str
    api_key: str
    endpoint: str
    model: str


def get_llm_config(api_key_override: str | None = None) -> LLMConfig | None:
    deepseek_key = (api_key_override or _secret("DEEPSEEK_API_KEY") or "").strip()
    if deepseek_key:
        return LLMConfig(
            provider="DeepSeek",
            api_key=deepseek_key,
            endpoint=_secret("DEEPSEEK_API_ENDPOINT", DEEPSEEK_ENDPOINT),
            model=_secret("DEEPSEEK_MODEL", DEEPSEEK_MODEL),
        )

    generic_key = (_secret("LLM_API_KEY") or "").strip()
    if not generic_key:
        return None
    return LLMConfig(
        provider=_secret("LLM_PROVIDER", "OpenAI-compatible"),
        api_key=generic_key,
        endpoint=_secret("LLM_API_ENDPOINT", "https://api.openai.com/v1/chat/completions"),
        model=_secret("LLM_MODEL", "gpt-4o-mini"),
    )


def _secret(name: str, default: str = "") -> str:
    env_value = os.getenv(name)
    if env_value:
        return env_value
    try:
        import streamlit as st

        value = st.secrets.get(name, default)
    except Exception:
        value = default
    return str(value)


def extract_entities(text: str, category_name: str, api_key_override: str | None = None) -> dict:
    config = get_llm_config(api_key_override)
    if config is None:
        return {"enabled": False, "provider": "", "entities": [], "raw": ""}

    prompt = (
        "你是 Amazon 北美站广告与 Listing 合规审核助手。"
        "请从广告文案中抽取可能的风险表达，重点关注：误导性宣传、医疗/FDA 宣称、"
        "平台背书、侵权品牌暗示、儿童安全、危险品、农药/消毒、食品过敏原、环保和认证宣称。"
        "只返回 JSON，格式为："
        '{"entities":[{"text":"...","risk":"...","reason":"...","suggestion":"..."}]}。\n'
        f"Amazon 类目：{category_name}\n"
        f"广告文案：{text}"
    )
    payload = {
        "model": config.model,
        "messages": [
            {"role": "system", "content": "你只输出 JSON，不输出额外解释。"},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.1,
        "response_format": {"type": "json_object"},
    }
    headers = {"Authorization": f"Bearer {config.api_key}", "Content-Type": "application/json"}

    try:
        response = _post_chat_completion(config.endpoint, payload, headers)
        content = response.json()["choices"][0]["message"]["content"]
        return {
            "enabled": True,
            "provider": config.provider,
            "entities": parse_entities(content),
            "raw": content,
        }
    except Exception as exc:  # noqa: BLE001 - demo should degrade gracefully.
        return {
            "enabled": True,
            "provider": config.provider,
            "entities": [],
            "raw": _friendly_error(config, exc),
        }


def parse_entities(content: str) -> list[dict[str, str]]:
    try:
        cleaned = content.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            cleaned = cleaned.removeprefix("json").strip()
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        return []

    entities = data.get("entities", [])
    if not isinstance(entities, list):
        return []
    normalized = []
    for item in entities:
        if not isinstance(item, dict):
            continue
        normalized.append(
            {
                "text": str(item.get("text", "")).strip(),
                "risk": str(item.get("risk", "")).strip(),
                "reason": str(item.get("reason", "")).strip(),
                "suggestion": str(item.get("suggestion", "")).strip(),
            }
        )
    return [item for item in normalized if item["text"] or item["risk"]]


def _post_chat_completion(endpoint: str, payload: dict, headers: dict) -> requests.Response:
    errors: list[str] = []
    for url in _candidate_chat_urls(endpoint):
        for attempt in range(2):
            try:
                response = requests.post(
                    url,
                    json=payload,
                    headers={**headers, "Connection": "close"},
                    timeout=(10, 45),
                )
                response.raise_for_status()
                return response
            except RequestException as exc:
                errors.append(f"{url}: {exc}")
                if attempt == 0:
                    time.sleep(0.8)
    raise RuntimeError("；".join(errors[-4:]))


def _candidate_chat_urls(endpoint: str) -> list[str]:
    cleaned = endpoint.rstrip("/")
    parsed = urlparse(cleaned)
    if cleaned.endswith("/chat/completions"):
        candidates = [cleaned]
        if parsed.path == "/chat/completions":
            candidates.append(cleaned.replace("/chat/completions", "/v1/chat/completions"))
        return _dedupe(candidates)
    if cleaned.endswith("/v1"):
        return [f"{cleaned}/chat/completions"]
    if cleaned.endswith("/v1/chat/completions"):
        return [cleaned]
    return _dedupe([f"{cleaned}/chat/completions", f"{cleaned}/v1/chat/completions"])


def _dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value not in seen:
            result.append(value)
            seen.add(value)
    return result


def _friendly_error(config: LLMConfig, exc: Exception) -> str:
    message = str(exc)
    if "UNEXPECTED_EOF_WHILE_READING" in message or "SSLEOFError" in message:
        return (
            f"{config.provider} 调用失败：HTTPS 连接在 TLS 握手/读取阶段被中断。\n\n"
            "已自动尝试 `/chat/completions` 与 `/v1/chat/completions` 两种路径，仍未成功。"
            "这通常不是文案检测逻辑错误，常见原因是本机网络、代理、公司/校园网 TLS 拦截、"
            "或 DeepSeek 网关临时断连。\n\n"
            "可尝试：\n"
            "1. 确认浏览器能打开 https://api.deepseek.com；\n"
            "2. 如果你使用代理，给当前终端配置 HTTPS_PROXY/HTTP_PROXY；\n"
            "3. 将 `DEEPSEEK_API_ENDPOINT` 改为 `https://api.deepseek.com/v1` 后重启；\n"
            "4. 稍后重试。规则图谱检测不依赖 LLM，仍可正常使用。"
        )
    return f"{config.provider} 调用失败：{message}"

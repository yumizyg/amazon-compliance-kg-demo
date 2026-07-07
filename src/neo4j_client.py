from __future__ import annotations

import os
from dataclasses import dataclass

from neo4j import GraphDatabase

from src.risk_detector import Rule


@dataclass(frozen=True)
class Neo4jConfig:
    uri: str
    user: str
    password: str


def get_neo4j_config() -> Neo4jConfig | None:
    uri = os.getenv("NEO4J_URI")
    user = os.getenv("NEO4J_USER")
    password = os.getenv("NEO4J_PASSWORD")
    if not all([uri, user, password]):
        return None
    return Neo4jConfig(uri=uri, user=user, password=password)


def import_rules_if_configured(rules: list[Rule]) -> str:
    config = get_neo4j_config()
    if config is None:
        return "Neo4j 未配置，当前使用本地图谱模式。"

    driver = GraphDatabase.driver(config.uri, auth=(config.user, config.password))
    try:
        with driver.session() as session:
            session.execute_write(_upsert_rules, rules)
        return "Neo4j 已配置，规则图谱已同步。"
    except Exception as exc:  # noqa: BLE001 - demo should stay runnable.
        return f"Neo4j 同步失败，已回退本地图谱模式：{exc}"
    finally:
        driver.close()


def _upsert_rules(tx, rules: list[Rule]) -> None:
    query = """
    MERGE (w:ViolationWord {name: $term})
    MERGE (t:ViolationType {name: $violation_type})
    MERGE (r:PlatformRule {name: $platform_rule})
    MERGE (p:EnforcementAction {name: $enforcement_action})
    MERGE (s:Suggestion {name: $suggestion})
    MERGE (w)-[:BELONGS_TO]->(t)
    MERGE (t)-[:VIOLATES]->(r)
    MERGE (r)-[:MAPS_TO]->(p)
    MERGE (t)-[:CAN_BE_FIXED_BY]->(s)
    """
    for rule in rules:
        tx.run(
            query,
            term=rule.term,
            violation_type=rule.violation_type,
            platform_rule=rule.platform_rule,
            enforcement_action=rule.enforcement_action,
            suggestion=rule.suggestion,
        )

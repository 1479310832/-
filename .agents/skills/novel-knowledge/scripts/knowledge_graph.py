#!/usr/bin/env python3
"""
知识图谱工具 - knowledge_graph.py

纯数据访问工具，提供基础的搜索和索引功能。

功能:
1. 搜索知识图谱: python {SKILL_DIR}/scripts/knowledge_graph.py search <query>
2. 创建/更新对象: python {SKILL_DIR}/scripts/knowledge_graph.py update <type> <name>
3. 查询关系: python {SKILL_DIR}/scripts/knowledge_graph.py relations <entity_id>
4. 按标签查询: python {SKILL_DIR}/scripts/knowledge_graph.py tags <tag>
5. 重建索引: python {SKILL_DIR}/scripts/knowledge_graph.py rebuild
"""

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List, Any


def _resolve_project_root(explicit: Optional[str] = None) -> Path:
    if explicit:
        p = Path(explicit).resolve()
        if p.is_dir():
            return p
    env_root = os.environ.get("NOVEL_PROJECT_ROOT")
    if env_root:
        p = Path(env_root).resolve()
        if p.is_dir():
            return p
    cwd = Path.cwd().resolve()
    if (cwd / "memory").is_dir() or (cwd / "chapters").is_dir():
        return cwd
    ws_root = Path(__file__).resolve().parents[4]
    candidates = [
        d for d in sorted(ws_root.iterdir())
        if d.is_dir() and not d.name.startswith(".") and (d / "memory" / "_graph.json").is_file()
    ]
    if len(candidates) == 1:
        return candidates[0]
    return ws_root


PROJECT_ROOT = _resolve_project_root()
MEMORY_DIR = PROJECT_ROOT / "memory"
ENTITIES_DIR = MEMORY_DIR / "entities"
EVENTS_DIR = MEMORY_DIR / "future" / "40-events"
LEGACY_EVENTS_DIR = PROJECT_ROOT / "events"

# 图谱和索引文件路径
GRAPH_FILE = MEMORY_DIR / "_graph.json"
INDEX_FILE = MEMORY_DIR / "_index.json"


def _set_project_root(explicit: Optional[str] = None) -> None:
    global PROJECT_ROOT, MEMORY_DIR, ENTITIES_DIR, EVENTS_DIR, LEGACY_EVENTS_DIR, GRAPH_FILE, INDEX_FILE
    PROJECT_ROOT = _resolve_project_root(explicit)
    MEMORY_DIR = PROJECT_ROOT / "memory"
    ENTITIES_DIR = MEMORY_DIR / "entities"
    EVENTS_DIR = MEMORY_DIR / "future" / "40-events"
    LEGACY_EVENTS_DIR = PROJECT_ROOT / "events"
    GRAPH_FILE = MEMORY_DIR / "_graph.json"
    INDEX_FILE = MEMORY_DIR / "_index.json"


def load_graph() -> Dict[str, Any]:
    """加载知识图谱"""
    if GRAPH_FILE.exists():
        with open(GRAPH_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"version": "1.0", "entities": {}, "relations": []}


def load_index() -> Dict[str, Any]:
    """加载索引"""
    if INDEX_FILE.exists():
        with open(INDEX_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"version": "1.0", "name_index": {}, "tag_index": {}, "type_index": {}}


def save_graph(graph: Dict[str, Any]) -> None:
    """保存知识图谱"""
    with open(GRAPH_FILE, "w", encoding="utf-8") as f:
        json.dump(graph, f, ensure_ascii=False, indent=2)


def save_index(index: Dict[str, Any]) -> None:
    """保存索引"""
    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)


# 实体类型到目录的映射
ENTITY_TYPE_DIRS = {
    "character": "characters",
    "location": "locations",
    "item": "items",
    "faction": "factions",
    "concept": "concepts",
    "system": "systems",
    "event": "events"
}


def get_known_entities() -> Dict[str, List[str]]:
    """从索引中动态获取已知实体列表（用于辅助搜索）"""
    index = load_index()
    graph = load_graph()

    entities_by_type = {
        "characters": [],
        "locations": [],
        "items": [],
        "factions": []
    }

    # 从图谱中按类型收集实体名称
    for entity_id, entity_info in graph.get("entities", {}).items():
        entity_type = entity_info.get("type", "")
        entity_name = entity_info.get("name", "")

        if entity_type == "character" and entity_name:
            entities_by_type["characters"].append(entity_name)
        elif entity_type == "location" and entity_name:
            entities_by_type["locations"].append(entity_name)
        elif entity_type == "item" and entity_name:
            entities_by_type["items"].append(entity_name)
        elif entity_type == "faction" and entity_name:
            entities_by_type["factions"].append(entity_name)

    return entities_by_type


def get_template(entity_type: str, name: str) -> str:
    """生成实体模板（带 YAML frontmatter）"""
    date = datetime.now().strftime("%Y-%m-%d")
    id_prefix = {
        "character": "char", "location": "loc", "item": "item",
        "faction": "fac", "concept": "con", "system": "sys", "event": "event"
    }.get(entity_type, "entity")

    safe_name = re.sub(r"[^\w\u4e00-\u9fff-]", "_", name)
    entity_id = f"{id_prefix}_{safe_name}"

    templates = {
        "character": f"""---
id: {entity_id}
type: character
name: {name}
aliases: []
tags: [主角]
faction:
rank_or_tier:
relations: []
---

# {name}

> 一句话定位描述

## 基础信息
- **全名与译名锁**: {name}
- **种族 / 年龄**:
- **身份 / 阵营**:
- **能力与阶位**:

## 记忆点与声线（日轻立绘 & 银魂法）
- **视觉锚点**:
- **行为习惯**:
- **声线与称谓矩阵**:
- **核心反差**:

## 动机与底层逻辑
- **表面目标**:
- **深层执念**:

## 当前状态与认知边界
- **当前位置与随身关键物**:
- **已知情报与误判**:

## 背景经历
（待补充）
""",
        "location": f"""---
id: {entity_id}
type: location
name: {name}
aliases: []
tags: []
faction:
relations: []
---

# {name}

> 一句话西幻地理风物描述

## 基本信息
- **标准译名**: {name}
- **类型**: 王都/边境城镇/迷宫/大圣堂/要塞
- **地理位置与行程耗时**:

## 视觉与感官锚点
（待补充）

## 关联势力与角色
（待补充）
""",
        "item": f"""---
id: {entity_id}
type: item
name: {name}
aliases: []
tags: []
relations: []
---

# {name}

> 一句话器物描述

## 基本信息
- **标准译名**: {name}
- **类型**: 圣遗物/魔导具/冷兵器/炼金药剂/契约信物
- **当前持有者**:

## 外观与质感锚点
（待补充）

## 机制与限制代价
（待补充）
""",
        "faction": f"""---
id: {entity_id}
type: faction
name: {name}
aliases: []
tags: []
relations: []
---

# {name}

> 一句话势力定位

## 基本信息
- **标准译名**: {name}
- **类型**: 王室/封建大贵族/圣座教会/冒险者公会/商会/骑士团

## 权力结构与礼法敬称
（待补充）

## 核心利益与内部裂痕
（待补充）
""",
        "concept": f"""---
id: {entity_id}
type: concept
name: {name}
aliases: []
tags: []
relations: []
---

# {name}

> 一句话规则定义

## 核心机制
（待补充）

## 阶位划分与限制代价
（待补充）
""",
        "event": f"""---
id: {entity_id}
type: event
name: {name}
tags: []
relations: []
---

# {name}

## Position
- Volume:
- Timeline:

## 起
（待补充）

## 承
（待补充）

## 转
（待补充）

## 合
（待补充）

## Characters Involved
- **Protagonist**:
- **New Characters**:

## Notes
（待补充）
""",
    }
    return templates.get(entity_type, f"# {name}\n\n> 创建时间: {date}\n\n（待补充）\n")


@dataclass
class SearchResult:
    """搜索结果"""
    entity_id: str
    file: str
    title: str
    relevance: float
    snippet: str
    line_number: int
    matches: list


def load_file(filepath: Path) -> tuple[str, list[str]]:
    """加载文件内容"""
    if not filepath.exists():
        return "", []
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    return content, content.split("\n")


def extract_title(content: str, filepath: Path) -> str:
    """从 markdown 文件中提取标题（跳过 YAML frontmatter）"""
    # 跳过 YAML frontmatter
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            content = parts[2]

    match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
    return match.group(1).strip() if match else filepath.stem


def parse_frontmatter(content: str) -> Dict[str, Any]:
    """解析 YAML frontmatter（支持多行列表）"""
    if not content.startswith("---"):
        return {}

    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}

    frontmatter_text = parts[1].strip()
    result = {}

    try:
        import yaml
        result = yaml.safe_load(frontmatter_text) or {}
    except ImportError:
        # 零依赖标准库回退解析（完整支持 tags 与嵌套 relations 列表）
        current_key = None
        current_list = []
        current_item = None

        def _flush_item():
            nonlocal current_item
            if current_item is not None:
                current_list.append(current_item)
                current_item = None

        def _flush_key():
            nonlocal current_key, current_list
            _flush_item()
            if current_key is not None:
                result[current_key] = current_list
                current_key = None
                current_list = []

        for line in frontmatter_text.split("\n"):
            if not line.strip() or line.strip().startswith("#"):
                continue
            stripped = line.strip()

            # 列表项（支持普通字符串项和 "- key: value" 字典项）
            if stripped.startswith("- ") and current_key:
                _flush_item()
                item_text = stripped[2:].strip()
                if ":" in item_text:
                    k, v = item_text.split(":", 1)
                    current_item = {k.strip(): v.strip().strip("\"'")}
                else:
                    current_list.append(item_text.strip("\"'"))
                continue

            # 嵌套字典列表项的后续键（缩进的 "key: value"）
            if line.startswith(" ") and current_item is not None and ":" in stripped:
                k, v = stripped.split(":", 1)
                current_item[k.strip()] = v.strip().strip("\"'")
                continue

            # 顶层键值对
            if ":" in line and not line.startswith(" "):
                _flush_key()
                key, value = line.split(":", 1)
                key = key.strip()
                value = value.strip()

                if not value:
                    current_key = key
                    current_list = []
                elif value.startswith("[") and value.endswith("]"):
                    items = value[1:-1].strip()
                    result[key] = [i.strip().strip("\"'") for i in items.split(",")] if items else []
                elif value.isdigit():
                    result[key] = int(value)
                elif value.lower() in ("true", "false"):
                    result[key] = value.lower() == "true"
                else:
                    result[key] = value.strip("\"'")

        _flush_key()

    return result


def find_section(lines: list[str], start_line: int, context_lines: int = 5) -> str:
    """提取匹配位置周围的上下文片段"""
    start = max(0, start_line - context_lines)
    end = min(len(lines), start_line + context_lines + 1)
    result = []
    for i in range(start, end):
        prefix = ">>> " if i == start_line else "    "
        result.append(f"{prefix}{lines[i]}")
    return "\n".join(result)


def extract_keywords(text: str) -> list[str]:
    """从文本中提取关键词"""
    text = re.sub(r"[^\w\s\u4e00-\u9fff]", " ", text)
    keywords = []
    for match in re.finditer(r"[\u4e00-\u9fff]+", text):
        if len(match.group()) >= 2:
            keywords.append(match.group())
    for match in re.finditer(r"[a-zA-Z]+", text):
        if len(match.group()) >= 2:
            keywords.append(match.group().lower())
    return list(set(keywords))


def calculate_relevance(query_terms: list[str], content: str, title: str, tags: list = None) -> float:
    """计算相关性分数"""
    score = 0.0
    content_lower = content.lower()
    title_lower = title.lower()

    for term in query_terms:
        term_lower = term.lower()
        if term_lower in title_lower:
            score += 10.0
        count = content_lower.count(term_lower)
        score += min(count * 0.5, 5.0)
        if term in title:
            score += 3.0
        if term in content:
            score += 1.0

    # 标签匹配加分
    if tags:
        for term in query_terms:
            for tag in tags:
                if term.lower() in tag.lower():
                    score += 5.0

    return score


def search_in_file(filepath: Path, query_terms: list[str], entity_id: str = None) -> list[SearchResult]:
    """在单个文件中搜索"""
    results = []
    content, lines = load_file(filepath)
    if not content:
        return results

    title = extract_title(content, filepath)
    frontmatter = parse_frontmatter(content)
    tags = frontmatter.get("tags", [])

    base_relevance = calculate_relevance(query_terms, content, title, tags)
    if base_relevance == 0:
        return results

    matched_lines = []
    for i, line in enumerate(lines):
        line_matches = [t for t in query_terms if t.lower() in line.lower()]
        if line_matches:
            matched_lines.append((i, line_matches))

    if not matched_lines:
        return results

    for line_num, line_matches in matched_lines[:3]:
        results.append(SearchResult(
            entity_id=entity_id or filepath.stem,
            file=str(filepath.relative_to(PROJECT_ROOT)),
            title=title,
            relevance=base_relevance + len(line_matches) * 2,
            snippet=find_section(lines, line_num),
            line_number=line_num + 1,
            matches=list(set(line_matches))
        ))
    return results


def get_all_entity_files() -> List[Path]:
    """获取所有实体文件"""
    files = []
    if ENTITIES_DIR.exists():
        for subdir in ENTITIES_DIR.iterdir():
            if subdir.is_dir():
                for f in subdir.rglob("*.md"):
                    if f.name != "README.md":
                        files.append(f)
    return files


def search_knowledge(query: str, search_type: Optional[str] = None, limit: int = 10) -> list[dict]:
    """搜索知识图谱"""
    query_terms = extract_keywords(query)
    if not query_terms:
        return []

    all_results = []

    # 先检查索引，快速查找
    index = load_index()

    # 名称精确匹配
    for term in query_terms:
        if term in index.get("name_index", {}):
            entity_id = index["name_index"][term]
            graph = load_graph()
            if entity_id in graph.get("entities", {}):
                entity_info = graph["entities"][entity_id]
                filepath = MEMORY_DIR / entity_info.get("file", "")
                if filepath.exists():
                    results = search_in_file(filepath, query_terms, entity_id)
                    all_results.extend(results)

    # 搜索实体文件
    entity_files = get_all_entity_files()

    # 按类型过滤
    if search_type:
        type_dir = ENTITY_TYPE_DIRS.get(search_type, search_type)
        entity_files = [f for f in entity_files if type_dir in str(f)]

    for filepath in entity_files:
        results = search_in_file(filepath, query_terms)
        all_results.extend(results)

    # 搜索 events（含 memory/future/40-events/ 与兼容旧目录 events/）
    for ev_dir in (EVENTS_DIR, LEGACY_EVENTS_DIR):
        if ev_dir.exists():
            for filepath in ev_dir.glob("*.md"):
                results = search_in_file(filepath, query_terms)
                all_results.extend(results)

    all_results.sort(key=lambda x: x.relevance, reverse=True)
    return [asdict(r) for r in all_results[:limit]]


def get_entity_relations(entity_id: str) -> Dict[str, Any]:
    """获取实体的所有关系"""
    graph = load_graph()
    relations = {"entity_id": entity_id, "outgoing": [], "incoming": []}

    if entity_id not in graph.get("entities", {}):
        return relations

    for rel in graph.get("relations", []):
        if rel["from"] == entity_id:
            relations["outgoing"].append(rel)
        if rel["to"] == entity_id:
            relations["incoming"].append(rel)

    return relations


def search_by_tag(tag: str) -> List[Dict[str, Any]]:
    """按标签搜索实体"""
    index = load_index()
    graph = load_graph()

    entity_ids = index.get("tag_index", {}).get(tag, [])
    results = []

    for entity_id in entity_ids:
        if entity_id in graph.get("entities", {}):
            results.append(graph["entities"][entity_id])

    return results


def get_entity_filepath(entity_type: str, name: str) -> Path:
    """获取实体文件路径"""
    if entity_type == "event":
        target_dir = EVENTS_DIR
    else:
        subdir = ENTITY_TYPE_DIRS.get(entity_type, entity_type)
        target_dir = ENTITIES_DIR / subdir
        target_dir.mkdir(parents=True, exist_ok=True)

    safe_name = re.sub(r"[^\w\u4e00-\u9fff-]", "_", name)
    return target_dir / f"{safe_name}.md"


def update_entity(entity_type: str, name: str, content: Optional[str] = None) -> dict:
    """创建或更新实体，同时更新知识图谱和索引"""
    filepath = get_entity_filepath(entity_type, name)

    # 1. 创建/更新实体文件
    if content:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        action = "updated"
    elif filepath.exists():
        action = "exists"
    else:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(get_template(entity_type, name))
        action = "created"

    # 2. 读取实体文件，解析 frontmatter
    file_content, _ = load_file(filepath)
    frontmatter = parse_frontmatter(file_content)

    # 3. 更新知识图谱
    graph = load_graph()
    entity_id = frontmatter.get("id", filepath.stem)

    graph["entities"][entity_id] = {
        "name": frontmatter.get("name", name),
        "type": frontmatter.get("type", entity_type),
        "tags": frontmatter.get("tags", []),
        "aliases": frontmatter.get("aliases", []),
        "file": str(filepath.relative_to(PROJECT_ROOT)),
        "description": extract_title(file_content, filepath)
    }

    # 处理关系（如果 frontmatter 中有 relations 字段）
    if "relations" in frontmatter:
        relations = frontmatter.get("relations", [])
        if isinstance(relations, list):
            for rel in relations:
                if isinstance(rel, dict) and "target" in rel:
                    graph["relations"].append({
                        "from": entity_id,
                        "to": rel.get("target"),
                        "type": rel.get("relation", "related_to"),
                        "note": rel.get("description", "")
                    })

    save_graph(graph)

    # 4. 更新索引
    index = load_index()

    # 确保 tag_index 存在
    if "tag_index" not in index:
        index["tag_index"] = {}

    # 名称索引
    index["name_index"][frontmatter.get("name", name)] = entity_id

    # 标签索引
    for tag in frontmatter.get("tags", []):
        if tag not in index["tag_index"]:
            index["tag_index"][tag] = []
        if entity_id not in index["tag_index"][tag]:
            index["tag_index"][tag].append(entity_id)

    # 类型索引
    etype = frontmatter.get("type", entity_type)
    if etype not in index["type_index"]:
        index["type_index"][etype] = []
    if entity_id not in index["type_index"][etype]:
        index["type_index"][etype].append(entity_id)

    save_index(index)

    return {"status": "success", "action": action, "type": entity_type,
            "name": name, "entity_id": entity_id,
            "file": str(filepath.relative_to(PROJECT_ROOT))}


def rebuild_index() -> dict:
    """重建知识图谱和索引（从文件系统扫描）"""
    graph = {
        "version": "1.0",
        "entities": {},
        "relations": []
    }
    index = {
        "version": "1.0",
        "name_index": {},
        "tag_index": {},
        "type_index": {},
        "faction_index": {}
    }

    entities_count = 0

    # 1. 扫描实体文件
    if ENTITIES_DIR.exists():
        for subdir in ENTITIES_DIR.iterdir():
            if subdir.is_dir():
                for filepath in subdir.rglob("*.md"):
                    if filepath.name == "README.md":
                        continue

                    content, _ = load_file(filepath)
                    if not content:
                        continue

                    frontmatter = parse_frontmatter(content)
                    entity_id = frontmatter.get("id", filepath.stem)
                    name = frontmatter.get("name", filepath.stem)
                    entity_type = frontmatter.get("type", "")
                    tags = frontmatter.get("tags", [])
                    faction = frontmatter.get("faction", "")
                    aliases = frontmatter.get("aliases", [])

                    # 添加到图谱
                    rank_or_tier = frontmatter.get("rank_or_tier", "")
                    graph["entities"][entity_id] = {
                        "name": name,
                        "type": entity_type,
                        "tags": tags,
                        "aliases": aliases,
                        "faction": faction,
                        "rank_or_tier": rank_or_tier,
                        "file": str(filepath.relative_to(PROJECT_ROOT)),
                        "description": extract_title(content, filepath)
                    }

                    # 处理关系
                    if "relations" in frontmatter:
                        relations = frontmatter.get("relations", [])
                        if isinstance(relations, list):
                            for rel in relations:
                                if isinstance(rel, dict) and "target" in rel:
                                    graph["relations"].append({
                                        "from": entity_id,
                                        "to": rel.get("target"),
                                        "type": rel.get("relation", "related_to"),
                                        "note": rel.get("description", "")
                                    })

                    # 更新索引
                    if name:
                        index["name_index"][name] = entity_id
                    for alias in aliases:
                        index["name_index"][alias] = entity_id
                    for tag in tags:
                        if tag not in index["tag_index"]:
                            index["tag_index"][tag] = []
                        if entity_id not in index["tag_index"][tag]:
                            index["tag_index"][tag].append(entity_id)
                    if entity_type:
                        if entity_type not in index["type_index"]:
                            index["type_index"][entity_type] = []
                        if entity_id not in index["type_index"][entity_type]:
                            index["type_index"][entity_type].append(entity_id)
                    if faction:
                        if faction not in index["faction_index"]:
                            index["faction_index"][faction] = []
                        if entity_id not in index["faction_index"][faction]:
                            index["faction_index"][faction].append(entity_id)

                    entities_count += 1

    # 2. 扫描事件文件（memory/future/40-events/ 及旧 events/）
    for ev_dir in (EVENTS_DIR, LEGACY_EVENTS_DIR):
        if ev_dir.exists():
            for filepath in sorted(ev_dir.glob("*.md")):
                content, _ = load_file(filepath)
                if not content:
                    continue

                frontmatter = parse_frontmatter(content)
                entity_id = frontmatter.get("id", filepath.stem)
                name = frontmatter.get("name", extract_title(content, filepath))
                tags = frontmatter.get("tags", [])

                graph["entities"][entity_id] = {
                    "name": name,
                    "type": "event",
                    "tags": tags,
                    "aliases": [],
                    "file": str(filepath.relative_to(PROJECT_ROOT)),
                    "description": extract_title(content, filepath)
                }

                if name:
                    index["name_index"][name] = entity_id
                for tag in tags:
                    if tag not in index["tag_index"]:
                        index["tag_index"][tag] = []
                    if entity_id not in index["tag_index"][tag]:
                        index["tag_index"][tag].append(entity_id)
                if "event" not in index["type_index"]:
                    index["type_index"]["event"] = []
                if entity_id not in index["type_index"]["event"]:
                    index["type_index"]["event"].append(entity_id)

                entities_count += 1

    # 3. 保存图谱和索引
    save_graph(graph)
    save_index(index)

    return {"status": "success", "entities_indexed": entities_count, "project_root": str(PROJECT_ROOT)}


def export_glossary(entity_type: Optional[str] = None) -> List[Dict[str, Any]]:
    """导出专有译名、别名、阵营与阶位锁定表"""
    graph = load_graph()
    entries = []
    for eid, info in graph.get("entities", {}).items():
        etype = info.get("type", "")
        if etype == "event":
            continue
        if entity_type and etype != entity_type:
            continue
        entries.append({
            "id": eid,
            "type": etype,
            "name": info.get("name", ""),
            "aliases": info.get("aliases", []),
            "faction": info.get("faction", ""),
            "rank_or_tier": info.get("rank_or_tier", ""),
            "tags": info.get("tags", []),
            "file": info.get("file", ""),
        })
    type_order = {"character": 0, "faction": 1, "location": 2, "concept": 3, "item": 4}
    entries.sort(key=lambda x: (type_order.get(x["type"], 9), x["name"]))
    return entries


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="知识图谱与专有译名锁工具 - 搜索和管理中世纪西幻轻小说设定",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""示例:
  python .agents/skills/novel-knowledge/scripts/knowledge_graph.py glossary
  python .agents/skills/novel-knowledge/scripts/knowledge_graph.py search 圣座教会
  python .agents/skills/novel-knowledge/scripts/knowledge_graph.py update character 艾莉娅
  python .agents/skills/novel-knowledge/scripts/knowledge_graph.py relations char_艾莉娅
  python .agents/skills/novel-knowledge/scripts/knowledge_graph.py rebuild
"""
    )
    parser.add_argument("--project", "-p", default=None, help="显式指定书目项目目录")
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # glossary 命令
    glossary_parser = subparsers.add_parser("glossary", help="导出专有译名与称谓锁定表")
    glossary_parser.add_argument("--type", "-t", help="按类型过滤 (character/faction/location/concept/item)")
    glossary_parser.add_argument("--json", "-j", action="store_true", help="输出 JSON")

    # search 命令
    search_parser = subparsers.add_parser("search", help="搜索知识图谱")
    search_parser.add_argument("query", help="搜索查询")
    search_parser.add_argument("--type", "-t", help="限制搜索类型")
    search_parser.add_argument("--limit", "-l", type=int, default=10, help="返回结果数量")
    search_parser.add_argument("--json", "-j", action="store_true", help="输出 JSON")

    # update 命令
    update_parser = subparsers.add_parser("update", help="创建或更新实体")
    update_parser.add_argument("type", help="实体类型")
    update_parser.add_argument("name", help="实体名称")
    update_parser.add_argument("--content", "-c", help="实体内容")
    update_parser.add_argument("--json", "-j", action="store_true", help="输出 JSON")

    # relations 命令
    relations_parser = subparsers.add_parser("relations", help="查询实体关系")
    relations_parser.add_argument("entity_id", help="实体 ID")
    relations_parser.add_argument("--json", "-j", action="store_true", help="输出 JSON")

    # tags 命令
    tags_parser = subparsers.add_parser("tags", help="按标签查询")
    tags_parser.add_argument("tag", help="标签名称")
    tags_parser.add_argument("--json", "-j", action="store_true", help="输出 JSON")

    # rebuild 命令
    rebuild_parser = subparsers.add_parser("rebuild", help="重建索引")
    rebuild_parser.add_argument("--json", "-j", action="store_true", help="输出 JSON")

    args = parser.parse_args()
    _set_project_root(args.project)

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == "glossary":
        entries = export_glossary(args.type)
        if args.json:
            print(json.dumps(entries, ensure_ascii=False, indent=2))
        elif not entries:
            print(f"当前书目（{PROJECT_ROOT.name}）知识图谱暂无已登记实体。")
        else:
            print(f"═══ 专有译名与设定锁定表（项目：{PROJECT_ROOT.name}，共 {len(entries)} 项）═══")
            for e in entries:
                alias_str = f" | 别名/简称: {', '.join(e['aliases'])}" if e["aliases"] else ""
                fac_str = f" | 阵营: {e['faction']}" if e["faction"] else ""
                tier_str = f" | 阶位/头衔: {e['rank_or_tier']}" if e["rank_or_tier"] else ""
                print(f"  [{e['type']}] {e['name']}{alias_str}{fac_str}{tier_str}")

    elif args.command == "search":
        results = search_knowledge(args.query, args.type, args.limit)
        if args.json:
            print(json.dumps(results, ensure_ascii=False, indent=2))
        elif results:
            print(f"找到 {len(results)} 个结果:\n")
            for i, r in enumerate(results, 1):
                print(f"【{i}】{r['title']}")
                print(f"    ID: {r.get('entity_id', 'N/A')}")
                print(f"    文件: {r['file']} | 相关性: {r['relevance']:.1f}")
                print(f"    匹配: {', '.join(r['matches'])} | 位置: 第 {r['line_number']} 行\n")
                print(r['snippet'])
                print("-" * 60)
        else:
            print("未找到匹配结果")

    elif args.command == "update":
        result = update_entity(args.type, args.name, args.content)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            action_text = {"created": "已创建", "updated": "已更新", "exists": "已存在"}
            print(f"{action_text.get(result['action'], result['action'])}: {result['name']}")
            print(f"文件: {result['file']}")

    elif args.command == "relations":
        result = get_entity_relations(args.entity_id)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"实体: {args.entity_id}")
            print("=" * 60)
            if result['outgoing']:
                print("出向关系:")
                for rel in result['outgoing']:
                    print(f"  → [{rel['type']}] {rel['to']}" + (f" ({rel.get('note', '')})" if rel.get('note') else ""))
            if result['incoming']:
                print("入向关系:")
                for rel in result['incoming']:
                    print(f"  ← [{rel['type']}] {rel['from']}" + (f" ({rel.get('note', '')})" if rel.get('note') else ""))
            if not result['outgoing'] and not result['incoming']:
                print("无关系记录")

    elif args.command == "tags":
        results = search_by_tag(args.tag)
        if args.json:
            print(json.dumps(results, ensure_ascii=False, indent=2))
        elif results:
            print(f"标签 [{args.tag}] 下的实体:\n")
            for i, entity in enumerate(results, 1):
                print(f"{i}. {entity.get('name', 'N/A')} ({entity.get('type', 'N/A')})")
                print(f"   文件: {entity.get('file', 'N/A')}")
                if entity.get('tags'):
                    print(f"   标签: {', '.join(entity['tags'])}")
                print()
        else:
            print(f"未找到标签为 [{args.tag}] 的实体")

    elif args.command == "rebuild":
        result = rebuild_index()
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"索引重建完成，已索引 {result['entities_indexed']} 个实体")


if __name__ == "__main__":
    main()

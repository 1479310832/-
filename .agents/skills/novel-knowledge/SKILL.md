---
name: novel-knowledge
description: 小说知识图谱与专有译名锁数据访问层：实体搜索、专有译名表导出（glossary）、关系查询、标签查询、索引重建。供其他小说 skill 或子代理在检索世界观/角色/物品/势力设定与重建索引时调用。
---
# 知识图谱与专有译名锁工具

供其他 skill 与独立盲审子代理调用，负责零依赖检索设定、导出译名/称谓锁定表与重建索引。脚本支持自动探测当前活跃书目子目录（也可通过 `--project <书目录>` 或环境变量 `NOVEL_PROJECT_ROOT` 显式指定）。

## 命令

```bash
python .agents/skills/novel-knowledge/scripts/knowledge_graph.py [--project <书目录>] <command> [args]
```

### glossary — 导出专有译名与称谓锁定表（写作前 / 盲审前必跑）

```bash
python .agents/skills/novel-knowledge/scripts/knowledge_graph.py glossary [-t type] [-j]
```

一键输出全书已建档的角色、地点、势力、物品、体系标准译名、别名（aliases）、阵营归属与核心标签，防止西幻译名漂移。

### search — 搜索设定与事件卡

```bash
python .agents/skills/novel-knowledge/scripts/knowledge_graph.py search <query> [-t type] [-l limit] [-j]
```

### update — 创建/注册实体文件

```bash
python .agents/skills/novel-knowledge/scripts/knowledge_graph.py update <type> <name> [-j]
```

创建带中世纪西幻标准 YAML frontmatter 的模板文件（不覆盖已有文件），并同步索引。

### relations — 查询实体双向关系

```bash
python .agents/skills/novel-knowledge/scripts/knowledge_graph.py relations <entity_id>
```

### tags — 按标签查询实体

```bash
python .agents/skills/novel-knowledge/scripts/knowledge_graph.py tags <tag>
```

### rebuild — 重建知识图谱与索引（核心命令）

```bash
python .agents/skills/novel-knowledge/scripts/knowledge_graph.py rebuild
```

自动扫描 `memory/entities/` 下所有实体卡及 `memory/future/40-events/` 下所有事件卡，重新生成 `_graph.json` 和 `_index.json`。

## 实体文件 YAML Frontmatter 规范

```yaml
---
id: char_角色标准译名
name: 角色标准译名
type: character          # character / location / item / faction / concept
aliases: [简称, 封号, 假名]
tags: [主角, 冒险者]
faction: 所属势力或国度
rank_or_tier: 爵位/圣职/冒险者等级/魔导阶位
relations:
  - target: 目标实体id
    relation: 关系类型（如：效忠/宿敌/契约者）
    description: 关系与相互称谓说明
---
```

## 依赖

100% Python 标准库零第三方依赖，跨平台拉取即用。

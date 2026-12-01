# 实体文件格式与专有译名锁定规范

`memory/entities/` 按类别分为 5 个子目录：`characters/`、`locations/`、`factions/`、`items/`、`concepts/`。

每个实体 `.md` 文件顶部必须包含以下 YAML frontmatter，新增或修改后运行 `python .agents/skills/novel-knowledge/scripts/knowledge_graph.py rebuild` 重建知识图谱与译名锁：

```yaml
---
id: char_标准译名
name: 标准译名
type: character          # character / location / item / faction / concept
aliases: [简称, 封号]
tags: [标签1, 标签2]
faction: 所属势力
rank_or_tier: 爵位/圣职/冒险者等级/魔导阶位
relations:
  - target: 目标实体id
    relation: 关系类型
    description: 关系与相互称谓说明
---
```

# 中世纪日式西幻轻小说 — AI 写审分离创作工作区

本分支（`ln-west-fantasy`）是为新书量身搭建的**中世纪日式西幻轻小说（文库本向）**专属工作区，内置提纯升级后的 **15 个领域 Skills** 与 **5 道零依赖 Python 质检硬闸门**，开箱即用。

---

## 核心工作流特性

1. **纯正日轻文库本质感护栏（自动硬检）**
   - `ln_layout_checker.py` 强制校验：直角引号 `「……」` / `『……』` 配对闭合、**台词独立成段零夹心混排**、叙述段 ≤95 字呼吸感留白（防百字文字砖块）、规范转场符 `◇　◇　◇` / `◆　◆　◆`。
   - `ai_pattern_checker.py` 自动拦截：大模型高频套话、**中式古装/武侠/修真串味词**（客栈/时辰/银两/几丈/丹田/宗门等）、企划人设标签与系统框穿帮。
2. **西幻设定与专有译名强锁**
   - `knowledge_graph.py glossary` 一键导出全书角色、贵族领、圣座教会、冒险者等级、魔导具与术式的标准译名、别名及阶位头衔，杜绝译名漂移与敬称失序。
3. **严格写审分离闭环**
   - 主 Agent 负责雪花法事件推导与正文创作 → `run_all_checkers.py` 五联脚本硬检 → **独立只读 `research` 子代理盲审**（抓 POV 视角越界、礼法吃书与梗概感）→ `novel-sync` 回写 `past.md` 与伏笔表。
4. **企划与高潮爆点引擎**
   - `novel-taste`（7 维对比样例定文风）、`novel-discuss`（八模块西幻世界观 + 银魂记忆点角色卡 + 四层雪花事件画布）、`novel-bookplan`（STC 15 Beats + 文库本单卷迷你弧）、`booming`（10 套掀桌爆破）、`fuck-it`（同终点单章漫画感加戏）、`novel-training-ground`（非正史战斗试写）。

---

## 目录结构

```text
.
├── AGENTS.md                                 # 工作区级入口规则与五步闭环契约
├── README.md                                 # 工作流说明文档
├── .agents/skills/                           # 15 个日轻西幻创作 Skills + 零依赖 Python 工具链
└── 西幻轻小说新书/                            # 新书项目主目录（定书名后直接重命名）
    ├── AGENTS.md                             # 本书《小说宪法》
    ├── memory/                               # 知识图谱、专有译名锁、世界观、角色/势力/物品卡、分卷与事件卡
    ├── chapters/                             # 章节产物：e01/ch-0001/{大纲,上下文,正文}.md
    └── templates/                            # 日轻章节与角色卡模板
```

## 一键质检与图谱常用命令

```bash
# 导出当前书目专有译名与阶位锁定表
python .agents/skills/novel-knowledge/scripts/knowledge_graph.py glossary

# 重建知识图谱索引（含实体卡与 40-events 事件卡）
python .agents/skills/novel-knowledge/scripts/knowledge_graph.py rebuild

# 对章节正文运行全部 5 道硬检闸门
python .agents/skills/novel-polish/tools/run_all_checkers.py <正文.md路径>
```

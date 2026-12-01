# 《被当成零号耗材的我连夜跑路，最强魔女师傅却疯了一样追过来》— AI 日轻创作工作区

本分支（`ln-west-fantasy`）是完全独立的中世纪日式西幻轻小说（文库本向）创作工作区，内置提纯升级的 **15 个领域写作 Skills** 与 **5 道零依赖 Python 质检硬闸门**，换电脑拉取后即可直接无缝续写。

👉 **详细续写断点与指令速查请直接打开**：[被当成零号耗材跑路后/续写说明书.md](被当成零号耗材跑路后/续写说明书.md)

---

## 换电脑一步拉取指南（零第三方依赖）

```bash
# 首次克隆本新书分支
git clone -b ln-west-fantasy --single-branch https://github.com/1479310832/-.git zero-consumable-ln

# 若本地已有仓库，直接拉取切换分支
git fetch origin
git checkout ln-west-fantasy
git pull
```

用 Antigravity 打开目录后，直接发送 **「继续写第 2 章」** 即可自动启动五步写审分离闭环（读取 `done` 事件卡 → 撰写日轻文库本正文 → 5 项 Python 脚本硬检 `exit 0` → 独立只读 `research` 子代理盲审 → 修净交付）。

---

## 目录结构

```text
.
├── AGENTS.md                                 # 工作区级入口规则与强制五步写审分离闭环
├── README.md                                 # 仓库克隆与快速导航
├── .agents/skills/                           # 15 个日轻西幻创作 Skills + 零依赖 Python 工具链
└── 被当成零号耗材跑路后/                      # 本书项目主目录
    ├── 续写说明书.md                          # 📌 当前章节断点、下章看点与防忘护栏说明书
    ├── AGENTS.md                             # 本书《小说宪法》（7 维文风、人称、排版与感情尺度）
    ├── memory/                               # 知识图谱、专有译名锁、魔物与料理百科、人物卡、分卷与事件卡
    ├── chapters/                             # 章节产物：e01/ch-0001/{大纲,正文}.md
    └── templates/                            # 日轻章节与角色卡模板
```

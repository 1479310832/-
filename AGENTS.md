# 小说工作区入口规则（中世纪日式西幻轻小说工作流）

当前分支（`ln-west-fantasy`，待正式书名确定后可同步重命名分支与书目录）的活跃轻小说项目位于子目录：`西幻轻小说新书/`。

## 每次会话默认行为

1. **必读宪法**：处理任何剧情讨论、角色/世界观设计、写作、润色、返修或同步任务前，优先读取 `西幻轻小说新书/AGENTS.md`（含本书文库本排版铁律、7 维文风、人称规范与绝对红线）。
2. **工作区内置 15 个日轻西幻专属 Skills**：全部位于 `.agents/skills/`，纯 Python 标准库零第三方依赖，跨设备拉取即用。
3. **知识图谱与专有译名强锁**：`knowledge_graph.py`、`progress_chart.py`、`snapshot.py` 均已支持自动识别当前活跃书目录（亦可传 `--project "西幻轻小说新书"` 或环境变量 `NOVEL_PROJECT_ROOT`）。动笔写章节或盲审前，必须调用 `knowledge_graph.py glossary` 核对专有译名、别名与贵族/教会敬称。
4. **强制五步写审分离创作闭环（严禁主会话自己写自己审）**：只要用户要求撰写新章节（哪怕只说「继续写」「写下一章」），无需额外提醒，**必须严格按以下 5 步执行，不得跳步**：
   - ① **事件卡与译名锁前置**（`novel-discuss`）：确认 `memory/future/40-events/` 对应事件卡 `设计阶段: done` 且新登场核心角色/地点/体系已建档入库，否则先补全事件卡与实体；
   - ② **正文撰写**（`novel-write`）：完成四维气质与防 AI 腔前置反思后，按日轻文库本格式（台词 `「……」` 独占一段、叙述段 ≤95 字轻快留白、禁用中式古装串味词）展开章节正文；
   - ③ **五项本地脚本硬检**（`novel-polish`）：运行 `python .agents/skills/novel-polish/tools/run_all_checkers.py <正文路径>`（串联 `ai_pattern_checker` + `ln_layout_checker` + `translationese_checker` + `emotion_checker` + `fragment_checker --threshold 3`），修复违规直至 `exit 0`；
   - ④ **独立只读子代理盲审**（防视角越界、吃书与梗概感）：调用 `invoke_subagent`（`TypeName: "research"`），仅读取目标章节、`西幻轻小说新书/AGENTS.md`、`consistency-guard.md`、`fiction-humanizer-zh` 与知识图谱做独立盲审（重点抓 POV 视角越界、无咏唱术式凭空报官方名、贵族/教会敬称错乱、译名漂移与剧情梗概感），主会话按盲审报告修净后再次跑通 `run_all_checkers.py`；
   - ⑤ **状态同步与备份**（`novel-sync`）：经用户确认后，回写 `past.md`、伏笔追踪表、重建 `knowledge_graph.py rebuild` 并更新创作进度。
5. **Git 版本管理约定**：仅将 `.agents/`、`<当前新书目录>/`、`AGENTS.md`、`README.md`、`.gitignore` 纳入当前分支提交，不混入根目录其他未追踪历史文件。

<p align="center">
  <strong>AI-writer-helper</strong><br>
  <em>面向长篇连载的 AI 小说写作工作流系统</em>
</p>

<p align="center">
  <a href="https://docs.anthropic.com/en/docs/claude-code/overview"><img src="https://img.shields.io/badge/Claude%20Code-supported-6B46C1?style=flat-square" alt="Claude Code"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-GPL%203.0-blue?style=flat-square" alt="GPL 3.0"></a>
</p>

<p align="center">
  <img src="./assets/hero-overview.png" alt="AI-writer-helper 总览" width="900">
</p>

AI-writer-helper 是一套给 AI 编码助手使用的小说创作工作流系统。它不是“输入一句话自动吐完整小说”的工具，而是把长篇连载拆成可审计、可回滚、可持续维护的多阶段生产流程：设定、卷纲、章纲、内容填充、正文审计稿、润色候选、读者评审、归档更新。

本项目基于 [`modoojunko/awesome-novel-skill`](https://github.com/modoojunko/awesome-novel-skill) 修改，并结合长篇连载项目的实战反馈重新整理。发布形态上，AI-writer-helper 作为独立仓库在 [1713996226/AI_writer](https://github.com/1713996226/AI_writer) 维护，不隶属于原仓库。它重点解决 200 万字级别项目中常见的设定膨胀、上下文污染、事件漂移、数值冲突、修稿意见遗失和正文不可审计等问题。

> 个人使用免费。商业使用请遵守本项目授权说明。  
> 本项目采用 GPL-3.0 许可证。具体授权以本仓库的 `LICENSE` 和相关声明文件为准。

## 适合谁

- 想用 Claude Code 或兼容工具长期协作写小说的人。
- 正在写长篇、连载、系列文，而不是只做一次性短篇生成的人。
- 需要 AI 先补足事件、动作、因果和角色反应，再转写正文的人。
- 需要保留中间稿、评审报告和归档记录，方便回滚、复盘和继续生产的人。
- 对文章逻辑性、设定遗忘、章节节奏失控、数值前后矛盾比较敏感的人。

## 注意！

不要妄想着AI写出的小说能直接发布，建议人工精修。根据观察，“没AI味”和“写得好”在目前阶段无法兼容。即使更换更好的模型，也仅能减轻此问题，无法解决。可以考虑在润色阶段使用性能更加强大的模型（如GTP5.5），单纯润色的话消耗的token在一个相对可接受的范围内。

## 核心思路

原版流程更接近：

```text
设定 -> 卷纲 -> 章纲 -> prompt -> 正文 -> 归档
```

优化后的长篇生产链路是：

```text
设定
-> 卷纲
-> 节点
-> 章纲
-> content prompt
-> 内容填充稿
-> polish prompt
-> 正文审计稿
-> 润色正文候选
-> reader 评审
-> updater 归档与设定更新
```

![AI-writer-helper 工作流](./assets/workflow-overview.svg)

这条链路牺牲了一部分速度，换来更强的可控性。AI 在正文阶段不能随意改事件顺序、补新剧情或偷换因果；结构性建议会先进入建议文件，经过作者确认后再生效。

## 主要能力

### 多 Agent 写作流水线

系统由多个专职 agent 组成，按阶段接力完成长篇生产：

| Agent | 职责 |
| --- | --- |
| `novel-agent` | 总调度入口，读取项目状态，派发阶段任务，验证产物 |
| `volume-planner` | 规划卷纲、冲突阶梯、阶段节奏和章方向 |
| `chapter-planner` | 生成章纲、场景、画面、事件目的与信息差 |
| `prompt-crafter` | 生成 content prompt 与 polish prompt |
| `content-filler` | 生成内容填充稿，补足动作、因果、状态和信息变化 |
| `writer` | 依据内容填充稿生成正文草稿 |
| `style-polisher` | 对正文草稿执行 anti-ai、light 或 two-agent 润色 |
| `reader` | 评审正文候选，检查结构、设定、事件覆盖和阅读体验 |
| `updater` | 归档定稿，更新角色、伏笔、记忆、数值和项目状态 |

`novel-agent` 是入口和调度者，不直接代替子 agent 完成所有写作任务。

### 标准长篇生产链路

正式章节生产推荐按以下链路推进：

```text
设定
-> 卷纲
-> 节点 和 章纲
-> 章纲评审
-> content prompt 和 内容填充稿
-> 内容填评审
-> polish prompt 和 正文审计稿
-> 润色正文候选
-> reader 评审
-> updater 归档与设定更新
```

每个阶段都会写入明确文件，作者可以随时查看、暂停、修改、回滚或继续。

### 正文候选与归档

正文和润色候选统一保存在 `drafts/`，归档定稿保存在 `archives/`：

```text
drafts/vol-{N}-ch-{M}.md
drafts/vol-{N}-ch-{M}-anti-ai.md
drafts/vol-{N}-ch-{M}-light.md
drafts/vol-{N}-ch-{M}-two-agent.md
archives/vol-{N}-ch-{M}.md
```

归档后会生成同名 `.docx` 阅读副本，但 `.md` 仍是唯一正式源文件。

默认润色模式：

| 模式 | 用途 |
| --- | --- |
| `anti-ai` | 默认模式，稳健去 AI 腔，删除套话，保留结构 |
| `light` | 轻量润色，小幅改善文字呼吸 |
| `two-agent` | 深度润色，适合作者明确要求增强时使用 |

用户也可以在现有规则上扩展新的润色模式。

### 设定、数值与审计工具

`tools/` 中提供本地辅助脚本，用来检索设定、审计结构、统计字数和兜底调度：

| 工具 | 用途 |
| --- | --- |
| `setting_search.py` | 按文件名、别名和 Markdown 标题块检索大型设定库，先定位相关设定，再让 agent 读取命中源文本 |
| `setting_lint.py` | 检查角色设定和世界观设定的结构完整性 |
| `count_text.py` | 统计中文正文字符数，减少 AI 虚报字数 |
| `repair_mojibake.py` | 辅助修复 Windows 终端或文件中的编码乱码 |
| `orchestrator.py` | 当内置 sub-agent 调度受限时，用外部 Anthropic-compatible API 调度 agent |
| `format_archive_prose.py` | 归档 Markdown 生成 DOCX 阅读副本，临时规范引号和段落空白，并支持手动 DOCX 回流候选 |

关键数值由 `settings/numeric-ledger.md` 管理，适合记录金钱、等级、战力、时间跨度、距离、人数、物资数量、游戏或系统数值等容易在长篇中失控的信息。

## 核心改动

### 1. 增加内容填充稿

改动：正文不再直接从章纲生成，而是先由 `content-filler` 生成：

```text
contents/vol-{N}-ch-{M}-content.md
```

内容填充稿不是文学正文，而是“扩展事实稿”，负责补足动作过程、因果连接、角色反应、状态变化、信息变化、关键数值和场景承接。涉及新增、删除、提前、延后或合并关键事件的建议，只能写入 `reviews/vol-{N}-ch-{M}-event-suggestions.md`，不能直接混入正文事实源。

意义和好处：把“故事事实扩展”和“正文表达”拆开，可以减少 writer 在正文阶段擅自改事件、换顺序或补未确认信息的风险。作者也能先检查事件和因果，再决定是否进入正文生成。

### 2. 拆分 content prompt 与 polish prompt

改动：prompt 拆成两类：

```text
prompts/content/vol-{N}-ch-{M}-content-prompt.md
prompts/polish/vol-{N}-ch-{M}-polish-prompt.md
```

`content prompt` 服务内容填充，`polish prompt` 服务正文转写和润色。writer 默认以内容填充稿为唯一事实源。

意义和好处：原来一份 prompt 同时承担结构扩展和正文表达，职责容易混在一起。拆分后，每份 prompt 的目标更明确，审计时也能判断问题来自章纲、内容填充、prompt 还是正文阶段。

### 3. 将正文草稿、润色候选和归档定稿分离

改动：未归档正文都在 `drafts/`，包括原始正文草稿和各类润色候选；`archives/` 只保存 updater 归档后的定稿。

意义和好处：这让“候选稿”和“已确认正文”边界清楚。作者可以比较不同润色版本，reader 可以评审指定候选，updater 只在作者确认后归档，避免草稿误覆盖定稿。

### 4. 使用章节临时修稿意见

改动：同一章的修改意见会进入：

```text
.agent/revision-notes/vol-{N}-ch-{M}.md
```

后续章纲、prompt、内容填充、正文、reader 和归档阶段都必须读取并兑现这些意见。

意义和好处：多轮改稿时，AI 容易忘记前面已经确认过的要求。临时修稿意见相当于本章专用记事板，能降低重复沟通和意见遗失。它默认不进入长期记忆，避免一次性偏好污染后续全书。

### 5. 增加独立节点概念

改动：卷纲不再把每个规划单元固定映射为一章，而是先拆成独立的 `narrative_nodes`。节点只表示一段叙事推进，不等同于章节号。章纲生成前，会先把目标节点展开为节点大纲：

```text
chapters/nodes/vol-{N}-node-{K}.md
```

再根据节点的事件密度、场景重心、信息释放点和情绪峰值判断如何切章：

- 一个长节点可以拆成多章。
- 多个短节点可以合并成一章。
- 一个中等节点也可以单独成章。

意义和好处：原版“一个卷纲节点固定对应一章”的方式太僵硬，容易出现某些章节塞不下、某些章节又太空的情况。独立节点让卷纲先服务故事结构，再由章纲阶段决定实际章节拆分，更贴合真实写作中“先设计详细剧情，再决定切几章”的工作方式。

### 6. 章纲从“事件”升级为“画面”

改动：章纲下级结构从单纯 `事件` 调整为更适合正文转写的 `画面`。章节、场景和画面可以区分“功能”和“目的”：

- 普通章节使用 `本章功能`。
- 如果整章围绕一个核心事件，使用 `本章事件目的`、`本章战斗目的` 或 `本章对话目的`。
- 场景级核心事件只写目的，不同时写功能。
- 画面级目的写在画面句内，默认压缩过程。

意义和好处：这样能减少 AI 把一个画面误扩成整场戏，或把章节功能误判成单一事件。章纲会更接近正文可执行的镜头序列，后续内容填充也更稳定。

### 7. 重写战斗、对话与事件目的规则

改动：战斗、对话和普通事件共用一套目的判断：主目的、副目的、读者体验、事件后变化。战斗过程密度由所在层级决定：

- 章节级战斗：整章围绕同一场战斗展开，过程最重要。
- 场景级战斗：整个场景是一场战斗，过程和结果同等重要。
- 画面级战斗：只是场景中的一个画面节点，默认略写过程。

意义和好处：战斗不再只是“打得激烈”，而是必须完成它在故事中的作用。这样能减少同质化战斗描写，也方便 reader 检查正文是否真正完成章节任务。

### 8. 引入设定检索和设定审计

改动：大型设定库不再要求 agent 全量读取。`setting_search.py` 先按文件名、frontmatter aliases、标题和标题 aliases 定位相关设定，再让 agent 读取命中的文件或标题块。`setting_lint.py` 负责检查角色和世界观设定的结构完整性。

![设定检索机制](./assets/setting-search-model.svg)

意义和好处：这能控制设定 token 膨胀，避免把整个世界观库塞进上下文。agent 读取更少、更准，长篇写到几十章后仍能通过本地工具找回设定，而不是靠模型记忆硬撑。

### 9. 拆分世界观设定并分层管理角色

改动：`settings/world-setting.md` 改为总索引和文件地图，大段世界观正文拆到 `settings/world-setting/{english-category}/{中文主题}.md`。角色分为常驻 / 核心角色、背景板角色和群众角色：

```text
settings/character-setting/{中文角色名}.md
settings/character-setting/background/{中文角色名}.md
settings/character-setting/crowd/群众角色.md
```

意义和好处：世界观和角色设定不再越写越大、越写越难查。常驻角色保留完整心理和状态结构，背景板角色用轻结构，群众角色集中管理，能显著降低设定维护成本。

### 10. 增加数值台账

改动：新增 `settings/numeric-ledger.md` 和 `skills/numeric-ledger.md`，将 P0/P1 级关键数值纳入台账。

意义和好处：长篇里金钱、等级、战力、时间、距离、人数、物资等数字很容易前后矛盾。数值台账让 prompt-crafter、writer、reader 在涉及关键数值时有固定比对对象，发现冲突时写入 revision notes。

### 11. 增加外部 orchestrator 兜底

改动：新增 `tools/orchestrator.py`，在 Claude Code 自定义 sub-agent 或 Anthropic-compatible API 参数受限时，提供外部调度兜底。

意义和好处：当内置 sub-agent 调度失效时，项目仍然可以读取 agent 定义、上下文和 order 文件，通过外部 API 恢复多 agent 协作能力。它不是官方 sub-agent 的替代品，而是生产链路的应急工具。

### 12. 归档自动生成 DOCX 阅读副本

改动：updater 归档时会在写入 `archives/vol-{N}-ch-{M}.md` 后运行：

```powershell
python tools/format_archive_prose.py md-to-docx <final_archive> --force
```

`archives/vol-{N}-ch-{M}.md` 始终是正式源文件。DOCX 只是阅读、字数统计和人工精修副本；脚本只在临时 Markdown 中规范英文双引号和段落空白，不原地改写正式 `.md`。如果 Pandoc 或 DOCX 生成失败，归档流程不被阻断，但失败原因、DOCX 路径、引号修正数量和 warning 行号必须写入 `reviews/archive/vol-{N}-ch-{M}-archive-report.md`。

意义和好处：作者可以拿到更适合阅读和人工修改的 DOCX 文件，同时不会破坏 Markdown 源文件的可审计性。`docx-to-md` 只作为手动回流工具，生成候选稿，不会自动覆盖正式归档。

### 13. 用户精修基线自动推断

改动：归档学习不再要求作者每次手动说明“最终稿是从哪个机器润色版本开始改的”。当 order 中没有显式指定候选时，updater 会比较同章草稿、`anti-ai`、`light`、`two-agent` 等候选稿与最终归档稿的相似度。只有最高相似度至少 75%，且领先第二名至少 5 个百分点时，才自动选为采用基线；否则询问作者确认。

意义和好处：系统能把 `采用基线 -> final_archive` 记录为人工精修来源，把 `未润色正文 -> final_archive` 或 `contents -> final_archive` 单独记录为最终成稿偏好/内容填充稿转正文技巧，避免把“用户修正 AI 润色”和“整体成稿偏好”混为一类。只要采用基线可判断，归档人工精修学习会自动写入 `.claude/memory/polish-techniques.md`；作者确认只用于“无法判断采用基线”或后续把高频规则晋升到 `.claude/knowledge/anti-ai.md` / `.claude/knowledge/writer-style.md`。

### 14. 角色持有物追踪

改动：归档阶段会读取 `knowledge/equipment-tracking.md`，扫描本章正文中的装备和道具变化，并更新角色设定文件里的“持有物”表格。追踪范围包括获得、失去、替换和升级，表格会记录名称、类型、所在、来源、状态和备注。

意义和好处：长篇里装备、账号、载具、契约物和跨世界机制物很容易遗漏。持有物追踪把物品状态纳入归档维护，并区分 `现实` / `游戏` / `双世界`，减少后续章节写错装备归属或状态的风险。

### 15. 归档人工精修自动学习

改动：归档阶段会把作者已经采用并归档的最终正文视为确认事实。updater 会根据可比较基线学习作者的人工精修习惯，并写入：

```text
.claude/memory/polish-techniques.md
```

`polish-techniques.md` 专门记录从真实归档正文中学到的可复用精修技巧，例如句式节奏、对话口语化、段落拆分、动作替代解释、内容填充稿转正文的方法等。它不同于 `.agent/revision-notes/`：revision notes 是作者提出的临时修改意见，默认只对当前章生效；polish techniques 是从最终成稿反推出来的长期风格记忆。

确认制只用于作者提出的修改建议、审稿意见或临时 revision notes 是否晋升为长期规则；作者直接精修并归档的正文不再要求二次确认后才学习。归档报告会记录学习来源、比较文件和写入的技巧条目，方便后续回溯。

自动学习的基本链路是：

```text
选定 drafts 候选 / 自动推断采用基线
-> 对比 archives/vol-{N}-ch-{M}.md
-> 提取可复用精修技巧
-> 写入 .claude/memory/polish-techniques.md
-> 在 reviews/archive/vol-{N}-ch-{M}-archive-report.md 记录学习摘要
```

如果某些技巧会影响内容填充阶段的叙事大方向，updater 只会在归档报告中列为 `建议进入 content-fill-techniques.md 的候选规则`，不会自动写入内容填充白名单。作者确认后，才会从 `polish-techniques.md` 复制或提炼到 `content-fill-techniques.md`。

意义和好处：系统能把作者真实改稿习惯沉淀为长期润色经验，而不是只依赖一次性的 prompt 或人工口头说明。后续 writer、prompt-crafter 和 style-polisher 可以读取该文件，让正文转写与润色逐步贴近作者偏好。

### 16. 润色 SOP 以 light-polish 为权威入口

改动：`skills/light-polish.md` 被定义为正文润色的权威执行 SOP。即使一次任务只加载 skill 而没有加载 `agents/style-polisher.md`，也必须按 `light-polish.md` 中的输入边界和记忆规则执行。

润色前存在时必须读取：

```text
.claude/memory/polish-techniques.md
.claude/knowledge/anti-ai.md
.claude/knowledge/writer-style.md
settings/writing-style.md
```

其中 `polish-techniques.md` 在 `anti-ai`、`light`、`two-agent` 三种模式下都生效。终端摘要必须说明该文件是已读取、不存在，还是被作者明确要求跳过。

意义和好处：关键润色规则不再依赖 agent 文件是否被同时读取。无论用户通过 `@style-polisher`、`@novel-agent`，还是直接触发 light-polish skill，作者长期精修技巧都能进入润色上下文。

### 17. 内容填充技巧白名单

改动：内容填充阶段新增专用白名单：

```text
.claude/memory/content-fill-techniques.md
```

`content-filler` 和 `skills/content-fill.md` 在内容填充时只读取这个白名单，并在读取后完整应用其中所有规则。该文件只收会影响叙事大方向的技巧，例如场面搭建、信息组织、动作链、情绪触发、任务道具化、调查流程、战斗逻辑、机制呈现。

`content-filler` 不直接读取 `.claude/memory/polish-techniques.md`。`polish-techniques.md` 仍是归档人工精修学习总池，供 writer、prompt-crafter 的 polish prompt、style-polisher 和 light-polish 完整读取。只有经作者确认、适合前置到内容填充阶段的规则，才会从 `polish-techniques.md` 复制或提炼进 `content-fill-techniques.md`。

两条记忆通道的边界是：

| 文件 | 读取阶段 | 用途 |
| --- | --- | --- |
| `.claude/memory/polish-techniques.md` | writer、polish prompt、style-polisher、light-polish | 完整读取归档人工精修总池，用于正文转写、润色、去 AI 腔、句式节奏和最终表达 |
| `.claude/memory/content-fill-techniques.md` | content-filler、content prompt | 完整读取内容填充白名单，用于场面搭建、信息组织、动作链、情绪触发、任务道具化、调查流程、战斗逻辑、机制呈现 |

`content-fill-techniques.md` 是试运行白名单；多章验证稳定后，可由作者确认晋升到 `.claude/knowledge/content-fill-style.md`。

意义和好处：系统可以在内容填充阶段提前吸收“叙事大方向”经验，但不会把句式润色、段落节奏、反 AI 腔等正文表达规则提前塞进内容填充稿，避免破坏扩展事实稿的职责边界。

### 18. prompt 与 review 分类管理

改动：`prompts/` 与 `reviews/` 不再把所有 Markdown 文件平铺在根目录，而是按流程分类管理：

```text
prompts/content/
prompts/polish/

reviews/archive/
reviews/audit/
reviews/setup/
```

常用路径包括：

```text
prompts/content/vol-{N}-ch-{M}-content-prompt.md
prompts/polish/vol-{N}-ch-{M}-polish-prompt.md
reviews/vol-{N}-ch-{M}-event-suggestions.md
reviews/vol-{N}-ch-{M}-reader-review.md
reviews/archive/vol-{N}-ch-{M}-archive-report.md
reviews/vol-{N}-ch-{M}-outline-review.md
```

意义和好处：长篇连载会快速积累大量 prompt、审稿报告、归档报告和专项审计文件。分类后目录更稳定，agent 的读写边界也更清楚，便于回归测试、Git diff 和人工查找。

### 19. 缺 prompt 时自动补生成前置产物

改动：`novel-agent` 在调度内容填充或正文生成时，会先检查对应 prompt 是否存在且非空。

- 生成内容填充稿时，如果章纲存在但缺少 `prompts/content/vol-{N}-ch-{M}-content-prompt.md`，先调度 `prompt-crafter` 生成 content prompt，再进入 `content-filler`。
- 生成正文时，如果内容填充稿存在但缺少 `prompts/polish/vol-{N}-ch-{M}-polish-prompt.md`，先调度 `prompt-crafter` 生成 polish prompt，再进入 `writer` 和后续润色。
- 如果请求生成正文但内容填充稿也缺失，不自动跳过完整链路，而是询问作者是否退回内容填充阶段。

意义和好处：作者不需要每次手动检查 prompt 是否齐全，系统会自动补齐必要前置产物；同时不会在缺少内容填充稿时直接从章纲跳到正文，保持审计链路完整。

### 20. DOCX 回流作为手动候选入口

改动：`tools/format_archive_prose.py` 除了归档时的 Markdown 到 DOCX，还保留了手动 DOCX 回流能力：

```powershell
python tools/format_archive_prose.py docx-to-md .\archives\vol-1-ch-6.docx --output .\temp\vol-1-ch-6-from-docx.md
```

回流结果默认作为候选稿保存，不自动覆盖 `archives/` 中的正式 Markdown，也不自动参与归档学习。作者可以先把 DOCX 人工精修稿转回 Markdown，再自行比对、确认和接入后续流程。

意义和好处：既能用 DOCX 做阅读、字数统计和人工精修，又不破坏 Markdown 作为正式源文件的可审计性。复杂的 Word 修订痕迹、批注和样式不会自动进入主流程，减少误覆盖风险。

## 安装与初始化

你需要先安装一个支持 Skill 的 AI 编码助手。推荐使用 [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview)。

克隆仓库：

```powershell
git clone https://github.com/1713996226/AI_writer.git AI-writer-helper
cd AI-writer-helper
```

在你想放小说项目的位置运行初始化入口：

```powershell
python tools/init.py <your-novel-project-path>
```

如果省略 `<your-novel-project-path>`，`tools/init.py` 会在当前目录初始化小说项目。建议把小说项目放在仓库外部目录，避免把创作产物混入框架源码。

初始化完成后，进入你的小说项目目录，在 Claude Code 中使用 `@novel-agent` 开始写作。

## 开始写小说

在你想放小说项目的目录中启动 Claude Code，然后输入：

```text
帮我写本小说
```

首次启动时，agent 会引导你确认：

1. 题材类型：仙侠、玄幻、都市、悬疑、历史、科幻末世、西幻等。
2. 核心世界观：故事发生在哪里，有哪些基本规则。
3. 主要角色：主角、关键配角、势力关系、成长方向。
4. 写作风格：偏叙事、偏对话、爽文节奏、悬疑节奏、古风或现代口吻。
5. 长篇策略：先做完整设定，还是只确认核心规则后边写边补。

后续进入项目时，建议新会话第一句固定使用：

```text
@novel-agent 请读取 CLAUDE.md、story.md、.agent/status.md，恢复当前小说项目状态。后续必须按 novel workflow 推进；写正文前必须确认对应 prompt 文件存在且非空。
```

同一会话通常只需要启动一次。执行 `/clear`、退出重开或切换项目目录后，建议重新启动。

## 标准长篇工作流

正式生产章节时推荐使用：

```text
章纲
-> outline-review
-> content prompt
-> 内容填充稿 + event-suggestions
-> polish prompt
-> drafts 正文审计稿
-> drafts 润色正文候选
-> reader 评审
-> updater 归档
```

常用指令：

| 你说 | AI 做什么 |
| --- | --- |
| `帮我写本小说` | 首次加载 Skill，创建项目并讨论设定 |
| `@novel-agent` | 恢复当前项目状态并进入调度流程 |
| `写下一章` | 从当前状态继续生成下一章 |
| `先做内容填充稿` | 从章纲生成 `contents/` 事实稿 |
| `生成正文审计稿` | 从内容填充稿生成 `drafts/` |
| `执行 anti-ai 润色` | 由 `style-polisher` 生成润色候选 |
| `让 reader 评审这一章` | 对候选正文做读者评审 |
| `归档这一章` | 确认定稿并更新设定、状态、伏笔和记忆 |
| `看看进度` | 查看当前卷、章、阶段和待办 |
| `改一下第 X 段` | 把本章修改意见写入 revision notes 并执行 |
| `导入这本小说` | 导入已有草稿继续写 |
| `迁移项目` | 从旧版格式迁移到新版结构 |

## 快速润色路径

如果只是想测试润色质量，不建议跑完整 `@novel-agent` 主链路。可以明确指定只执行 `style-polisher`：

```text
只读取 drafts/vol-{N}-ch-{M}.md；
只执行 style-polisher anti-ai；
输出 drafts/vol-{N}-ch-{M}-anti-ai.md；
不改内容填充稿，不重写正文，不重新生成 prompt。
```

这条路径更快，适合比较不同模型的纯润色能力。正式连载仍建议使用完整链路。

## 项目结构

创建小说项目后，典型结构如下：

```text
{你的小说项目}/
├── story.md                         # 项目总索引：元信息、主线、卷规划
├── CLAUDE.md                        # 项目级工作规则和工具白名单
├── settings/                        # 世界观、题材、风格、时间线、数值台账
│   ├── world-setting.md             # 世界观总索引和文件地图
│   ├── world-setting/               # 世界观分类设定文件
│   │   ├── factions/
│   │   ├── geography/
│   │   ├── power-system/
│   │   ├── history/
│   │   ├── culture/
│   │   ├── laws-and-taboos/
│   │   ├── items-and-resources/
│   │   ├── mysteries/
│   │   └── pending/
│   ├── writing-style.md
│   ├── genre-setting.md
│   ├── timeline.md
│   ├── numeric-ledger.md
│   └── character-setting/           # 角色设定分层存储
│       ├── {中文角色名}.md           # 常驻 / 核心角色
│       ├── background/              # 背景板角色
│       └── crowd/群众角色.md         # 群众角色标题块
├── volumes/                         # 卷纲
├── chapters/                        # 节点大纲和章纲
│   ├── nodes/                       # 卷纲节点展开后的节点大纲
│   └── vol-{N}-ch-{M}.md            # 章纲
├── contents/                        # 内容填充稿
├── prompts/
│   ├── content/                     # 内容填充 prompt
│   └── polish/                      # 正文转写 / 润色 prompt
├── drafts/                          # 正文草稿和润色稿候选
├── archives/                        # 归档定稿
├── reviews/                         # 评审、建议、迁移、归档报告
│   ├── outline/                     # 章纲评审报告
│   │   └── vol-{N}-ch-{M}-outline-review.md
│   ├── events/                      # 事件修改建议
│   │   └── vol-{N}-ch-{M}-event-suggestions.md
│   ├── reader/                      # reader 审稿报告
│   │   └── vol-{N}-ch-{M}-reader-review.md
│   ├── volume-{N}-review.md
│   ├── volume-{N}-completion.md
│   ├── setup/                       # 初始化、设定迁移、格式审计报告
│   ├── archive/                     # 归档报告、DOCX 生成记录和用户精修学习候选
│   └── audit/                       # 专项审计材料
├── skills/                          # workflow SOP 文件
├── tools/                           # 本地检索、审计、统计、调度工具
├── request/                         # 长文本任务收件箱，建议手动创建
├── temp/                            # 临时材料，默认不读
├── .agent/
│   ├── status.md                    # 当前阶段、卷、章和进度
│   ├── revision-notes/              # 章节临时修稿意见
│   └── task/                        # 子 agent order 文件
└── .claude/
    ├── agents/                      # 项目内 agent 定义
    ├── knowledge/                   # 格式规范、场景技法、永久记忆
    └── memory/                      # 动态写作记忆
        ├── polish-techniques.md     # 归档人工精修学习总池
        └── content-fill-techniques.md # 内容填充阶段技巧白名单
```

所有核心产物都是 Markdown 文件，可以手动查看、编辑、提交 Git。

常用报告路径包括：章纲评审写入 `reviews/vol-{N}-ch-{M}-outline-review.md`，事件建议写入 `reviews/vol-{N}-ch-{M}-event-suggestions.md`，reader 审稿写入 `reviews/vol-{N}-ch-{M}-reader-review.md`，归档报告写入 `reviews/archive/vol-{N}-ch-{M}-archive-report.md`。

## 长篇使用建议

### 不要跳过入口

新会话没有先输入 `@novel-agent` 时，AI 容易按普通助手方式直接写正文，绕过 content prompt、polish prompt 和项目状态检查。每次新会话先恢复状态，可以减少流程漂移。

### 写正文前必须有 prompt

硬性约束：

```text
没有对应 prompt 文件，writer 禁止写正文。
prompt 文件为空，writer 禁止写正文。
如果 prompt 缺失，novel-agent 必须先调度 prompt-crafter。
```

已经写完但缺 prompt 的章节，不建议重写正文，而是补档 prompt，用于恢复审计链路和后续 reader 对照。

### temp 默认隔离

`temp/` 用于废稿、实验稿和临时材料。除非作者明确点名具体文件或目录，agent 默认不得读取、搜索、总结或引用 `temp/`。

这能减少废稿污染当前设定和正文判断。

### 长文本需求放进 request

不建议在终端里粘贴大段需求。推荐在小说项目中创建：

```text
request/today-task.md
request/feedback.md
request/plot-notes.md
request/revision-plan.md
```

然后在 Claude Code 中说：

```text
请读取 request/today-task.md 并执行。
```

这样更稳定，也方便沉淀每日任务和修改记录。

### 设定系统改进

新版 `settings/` 不再把世界观和角色设定堆进少数大文件，而是改成“可检索、可迁移、可审计”的本地 Markdown 设定库。

世界观采用总索引 + 分类文件：

```text
settings/world-setting.md
settings/world-setting/{english-category}/{中文主题}.md
```

`settings/world-setting.md` 只作为总索引和文件地图，不承载大段世界观正文。具体设定进入分类文件，例如 `factions/`、`geography/`、`power-system/`、`history/`、`culture/`、`laws-and-taboos/`、`items-and-resources/`、`mysteries/`、`pending/`。分类不确定或尚未确认的设定先进 `pending/`，避免混入已确认世界观。

世界观文件要求：

- 文件名使用中文主题，目录名使用英文分类。
- frontmatter 包含 `aliases`、`status`、`source`、`links`、`see_also`。
- 正文至少包含主题标题、已确认或待验证设定区、来源记录。
- 不手写 `backlinks`，反向链接由 `setting_search.py --backlinks` 查询。

角色设定按叙事重要性分层：

```text
settings/character-setting/{中文角色名}.md
settings/character-setting/background/{中文角色名}.md
settings/character-setting/crowd/群众角色.md
```

常驻 / 核心角色一人一文件，保留完整结构，包括基础信息、认知 6 层模型、关系、能力 / 技能边界、状态历史、情绪弧线和来源记录。背景板角色一人一文件，但使用轻结构，只记录基础信息、叙事功能、关系、已知事实、出场 / 提及记录和来源记录，不强行补 6 层模型。群众角色集中写入 `crowd/群众角色.md`，每个角色用一个标题块管理。

设定迁移和审计由 `setting-migration` workflow 处理，支持：

- `world-setting-split`：把旧 `world-setting.md` 的大段正文拆到分类文件。
- `setting-format-audit`：运行 `tools/setting_lint.py`，只读取报告中列出的异常文件并修复。
- `setting-relocate`：移动、拆分、合并、重命名已有设定文件，并同步 `links` / `see_also`。
- `full-setting-upgrade`：按顺序执行世界观拆分、角色分层、格式审计和迁移报告。

迁移报告默认写入：

```text
reviews/setup/setting-migration-report.md
```

缺失事实写“待补充”，不得由 AI 编造。移动或重命名设定前，需要检查 `links` / `see_also` 和反向链接；无法确定的冲突写入报告，等待作者确认。

### 控制设定 token 膨胀

长篇写到几十章后，不要让 agent 每次全量读取 `settings/`。本项目采用的是“本地工具先查询设定，再把命中结果反馈给 agent”的模式，而不是冷热分层模式。

```text
用户 / agent 提出设定查询需求
-> 运行 tools/setting_search.py
-> 工具按文件名、aliases、标题块检索
-> 返回命中的文件、标题路径、行号和直接从属内容
-> agent 只读取相关设定文件或标题块
-> 必要时再读取反向链接或关联文件
```

推荐用法：

```powershell
python tools/setting_search.py --root . --query "陈懿"
python tools/setting_search.py --root . --query "炼丹规则" --limit 10
python tools/setting_search.py --root . --backlinks --file settings/world-setting/修炼体系/灵根.md
```

这套模式的目标是让设定库继续保留为本地 Markdown 文件，但读取入口由工具控制。agent 不需要猜测该读哪些文件，也不需要把完整设定库放进上下文。`setting_lint.py` 则负责结构审计，帮助发现角色设定、世界观设定缺少 aliases、来源记录或关键标题的问题。

### 并行审稿用目录隔离

如果你想同时“继续生成新内容”和“审阅已有内容”，推荐复制目录或使用 Git worktree：

```text
your-novel/          # 主写作目录
your-novel-review/   # 审稿隔离目录
```

审稿会话只读正文和必要设定，只写 `reviews/`。主写作会话继续生成新章节，不读取未确认的审稿意见，除非作者明确要求。

## 外部 orchestrator

当 Claude Code 自定义 sub-agent 或 Anthropic-compatible API 参数受限时，可以使用：

```powershell
python tools/orchestrator.py `
  --project ..\your-novel `
  --agent volume-planner `
  --task "根据 story.md 和 settings 规划第一卷" `
  --response-out reviews\volume-planner-response.md
```

需要配置 `.env` 或环境变量：

```text
NOVEL_ORCH_API_KEY=
NOVEL_ORCH_BASE_URL=https://api.deepseek.com/anthropic
NOVEL_ORCH_MODEL=deepseek-chat
```

orchestrator 适合作为调度兜底，不建议替代主 workflow 的状态管理。

## Claude Code 权限建议

长篇生产会频繁创建和修改章节、prompt、内容填充稿和评审报告。可以在项目级 `.claude/settings.local.json` 中使用 `acceptEdits`，但仍建议细分权限。

推荐原则：

- 自动允许：`archives/`、`chapters/`、`contents/`、`drafts/`、`prompts/`、`reviews/`、`settings/`、`volumes/`、`.agent/`
- 仍需询问：`.claude/agents/`、`.claude/knowledge/`、`.claude/memory/`、`tools/`
- 直接禁止：`.env`、`.git/`、删除命令、`git push`、修改 `settings.local.json` 自身

不建议长期使用 `bypassPermissions` 或 `--dangerously-skip-permissions`，除非在容器或一次性隔离环境中。

## 贡献

欢迎贡献题材模板、反 AI 腔正反例、场景技法、agent 流程和工具脚本。详见 [CONTRIBUTING.md](./CONTRIBUTING.md)。

适合贡献的方向：

| 模块 | 路径 | 方向 |
| --- | --- | --- |
| Agent / Skill | `agents/`、`skills/` | 改进 agent 定义、补充 workflow SOP |
| 格式规范 | `knowledge/format-specs/` | 改进章纲、卷纲、记忆、终端输出规范 |
| 场景技法 | `knowledge/scene-craft/` | 战斗、对话、环境、群像、转场等写作方法 |
| 题材画像 | `knowledge/genre-example/` | 新增题材档案、角色倾向、节奏模板 |
| 反 AI 写作库 | `memory/anti-ai/` | 新增题材正反例、通用去 AI 腔规则 |
| 工具脚本 | `tools/` | 检索、审计、统计、迁移和调度工具 |

贡献原则：

- 改动要有明确问题驱动。
- 新功能要向后兼容，不破坏已有小说项目。
- 复杂改动建议先提 Issue 讨论。
- 修改子技能时同步更新对应 Skill 或 workflow 文档。

## 已知取舍

- 多阶段链路比单 prompt 慢，但更容易审计、回滚和持续维护。
- 润色不负责修复事件设计和场景调度，正文质量仍依赖内容填充稿质量。
- `event-suggestions` 只提出建议，不自动执行，降低自动化程度，但能避免 AI 擅自改剧情。
- `drafts/` 会保留正文草稿和润色稿候选，占用更多文件，但方便 diff 和问题定位。
- 当前知识库是文件系统知识库，不是真正的向量 RAG；在写到大量章节前，优先保证命名稳定、摘要可用和输入干净。

## 许可证与来源

AI-writer-helper 基于 [`modoojunko/awesome-novel-skill`](https://github.com/modoojunko/awesome-novel-skill) 修改，是面向长篇连载生产场景的二次开发版本。

发布和维护上，AI-writer-helper 是 [1713996226/AI_writer](https://github.com/1713996226/AI_writer) 下的独立仓库，不隶属于原仓库，也不代表原项目官方版本。更完整的来源说明见 [NOTICE.md](./NOTICE.md)。

本项目遵循 GPL-3.0。公开发布或二次开发时请保留：

- 本仓库 `LICENSE`
- 本仓库 `NOTICE.md`
- 原项目来源说明
- 本仓库版权与授权声明
- 对本项目的修改说明
- 任何被你额外引入的第三方代码、文档或素材的来源与许可证

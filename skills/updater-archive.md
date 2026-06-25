# updater-archive-sop

## 人工精修自动学习（高优先级纠偏）

归档人工精修学习不走 revision-notes 的“候选 -> 作者确认 -> 转正”流程。作者已经手工修改并归档的最终正文视为已接受反馈，updater 必须在归档时自动学习可复用润色技巧。

执行要求：

- 只要存在可比较来源和最终归档正文，就必须执行学习；不能静默跳过。
- 若能确定采用基线，直接比较 `采用基线 -> final_archive` 并学习；只有无法判断采用基线时才询问作者确认基线。
- 若存在 `contents/vol-{N}-ch-{M}-content.md`，同时比较 `contents -> final_archive`，归类为 `内容填充稿转正文技巧`。
- 若采用基线来自 `drafts/*polished*`、`drafts/*anti-ai*`、`archives/*polished*` 或其它机器润色候选，归类为 `人工精修机器润色稿技巧`。
- 学习结果自动追加到 `.claude/memory/polish-techniques.md`，每条必须记录章节、比较文件、技巧类别和可复用结论。
- 若某条技巧会影响内容填充阶段的叙事大方向，在归档报告中列为 `建议进入 content-fill-techniques.md 的候选规则`；不得自动写入 `.claude/memory/content-fill-techniques.md`。
- 归档报告必须写入 `人工精修学习摘要`：采用基线、比较来源、写入了哪些技巧、无法学习时的原因。
- 不得因为“未询问作者是否转正”而跳过人工精修学习；确认制只适用于 revision notes 中的修改建议/要求。

## 归档 DOCX 生成（高优先级）

归档 Markdown 定稿是系统源文件，必须保持为 `archives/vol-{N}-ch-{M}.md`，不得为了排版或引号规范而原地改写。归档写入 `.md` 后，必须自动生成同名 DOCX 阅读副本：

```powershell
python tools/format_archive_prose.py md-to-docx <final_archive> --force
```

执行要求：

- `<final_archive>` 是最终 Markdown 定稿，如 `archives/vol-{N}-ch-{M}.md`。
- DOCX 输出固定为同名路径，如 `archives/vol-{N}-ch-{M}.docx`。
- 脚本只在临时 Markdown 中修正英文双引号、清理段落空白并生成 DOCX，不修改正式 `.md`。
- DOCX 使用中文网文稿样式：正文首行缩进 2 字符、段前 0、段后适中、中文字体、舒适行距。
- Pandoc/DOCX 生成失败不阻断归档；必须在 `reviews/archive/vol-{N}-ch-{M}-archive-report.md` 记录失败原因。
- 归档报告必须记录：DOCX 路径、引号修正数量、奇数引号 warning 行号、空白/段落清理摘要、Pandoc 执行结果。
- `docx-to-md` 是手动回流工具，不纳入自动归档流程，updater 不得自动用 DOCX 回流结果覆盖正式 Markdown。

## 用户精修基线自动推断（高优先级）

归档时不要求作者每次手动说明“我是从哪个机器润色版本开始人工改的”。updater 必须先自动推断，只有模糊时才询问作者。

执行规则：

1. 如果 `.agent/task/archive-order.md` 明确给出 `draft_candidate` / `source` / `adopted_candidate`，直接使用该路径作为人工精修基线。
2. 如果 order 没有明确来源，收集同章候选：`drafts/vol-{N}-ch-{M}.md`、`drafts/vol-{N}-ch-{M}-anti-ai.md`、`drafts/vol-{N}-ch-{M}-two-agent.md`、`drafts/vol-{N}-ch-{M}-light.md`，以及 order 中额外指定的其它候选路径。
3. 将每个候选与 `archives/vol-{N}-ch-{M}.md` 比较相似度。可综合段落顺序、句段重合、特征短语、整体编辑距离做人工可解释判断。
4. 只有当最高相似度 >= 75%，且比第二名高出 >= 5 个百分点时，才自动选为“采用基线”。
5. 如果只有一个候选，直接使用该候选，并在报告中标注 `single candidate`。
6. 如果最高相似度 < 75%，或前两名差距 < 5 个百分点，停止精修学习，询问作者：“本章最终稿最接近哪个候选版本？”作者确认后再继续提取候选。
7. 如果不存在任何候选，跳过精修学习，并在归档报告标注 `无法区分草稿候选与用户精修`。

报告要求：

- 在 `reviews/archive/vol-{N}-ch-{M}-archive-report.md` 写入 `采用基线推断` 小节。
- 列出参与比较的候选、相似度判断、最终采用基线、是否需要作者确认。
- `采用基线 -> final_archive` 的差异写入 `用户精修学习候选`。
- `drafts/vol-{N}-ch-{M}.md -> final_archive` 的差异写入 `最终成稿偏好候选`，不得和“用户修正 AI 润色”混为一类。
- 若 `reviews/audit/vol-{N}-ch-{M}-ai-polish-baseline.md` 存在，可额外写入 `AI 润色修正候选`，但它不覆盖采用基线推断结果。
- 人工精修学习结果直接写入 `.claude/memory/polish-techniques.md`；只有无法判断采用基线时才询问作者确认基线。

归档时 lore-keeping 的标准操作流程。

## 一、输入检查

| 检查项 | 通过条件 | 失败处理 |
|---|---|---|
| `.agent/task/archive-order.md` | 存在，含 vol/chapter 号 | 报错给 novel-agent |
| `drafts/vol-{N}-ch-{M}.md` | 未润色正文草稿，存在则用于 diff | 不存在则跳过 diff，继续其他更新 |
| `drafts/vol-{N}-ch-{M}-anti-ai.md` / `-two-agent.md` / `-light.md` | 可归档正文候选 | 候选全缺失则报缺少可归档正文 |
| `.agent/revision-notes/vol-{N}-ch-{M}.md` | 存在则读取 | 作为本章改稿记忆来源，归档后清理 |
| `contents/vol-{N}-ch-{M}-content.md` | 存在 | 缺失则标注“无内容填充稿，跳过正文忠实度复核” |
| `archives/vol-{N}-ch-{M}.md` | 归档输出路径 | 已存在则先备份再覆盖 |
| `settings/character-setting/` | 可读写 | 不存在则创建目录 |
| `settings/character-setting/crowd/群众角色.md` | 可读写 | 不存在则创建 |
| `settings/timeline.md` | 可读写 | 不存在则创建文件 |
| `settings/numeric-ledger.md` | 可读写 | 不存在则创建文件 |
| `.agent/status.md` | 存在 | 报错给 novel-agent |

## 二、归档前检查

| 检查项 | 操作 |
|---|---|
| 正文候选存在？ | 默认按 `drafts/vol-{N}-ch-{M}-two-agent.md` → `drafts/vol-{N}-ch-{M}-anti-ai.md` → `drafts/vol-{N}-ch-{M}-light.md` → `drafts/vol-{N}-ch-{M}.md` 查找；全缺失则报缺少可归档正文 |
| 内容填充稿存在？ | `contents/vol-{N}-ch-{M}-content.md` 存在？缺失则标注风险，仍可由作者决定是否归档 |
| chapter.md 完整？ | memo + emotional_design 有值？缺失则标注风险 |

## 三、存档流程

### Step 1: 正文定稿

1. 选择归档正文，优先级：作者显式指定 > `drafts/vol-{N}-ch-{M}-two-agent.md` > `drafts/vol-{N}-ch-{M}-anti-ai.md` > `drafts/vol-{N}-ch-{M}-light.md` > `drafts/vol-{N}-ch-{M}.md`。
2. 归档输出固定为 `archives/vol-{N}-ch-{M}.md`。
3. 若 `archives/vol-{N}-ch-{M}.md` 已存在，先将旧归档文件备份到 `backups/` 或 `archives/history/`，再覆盖。
4. 将选中的 drafts 候选复制为定稿文件，不删除、不改名 drafts 中的任何候选稿。
5. 非标准润色稿不参与默认归档候选，包括 `drafts/vol-{N}-ch-{M}-polished.md`、`*.style-polished.md`、`*.anti-ai-polished.md`、`*.two-agent-polished.md`。作者显式指定这类文件时，归档报告必须标注“非标准流程产物”，并建议先用标准 style-polisher 重跑。
6. 复核归档文件内容无误。

### Step 2: 角色状态更新 + 情绪弧线

归档阶段不得把所有缺失设定的登场角色默认创建为常驻角色。未建档角色通常是轻量角色，必须先按层级判断。

#### 2.1 先检索角色是否已有记录

对每个正文出场/提及角色：

1. 用角色名、别名、称呼检索：
   - `settings/character-setting/{中文角色名}.md`
   - `settings/character-setting/background/{中文角色名}.md`
   - `settings/character-setting/crowd/群众角色.md` 的标题块
2. 已有常驻/核心角色文件：追加本幕状态变化、剧情履历、情绪弧线。
3. 已有背景板角色文件：追加 `## 出场/提及记录`，只在本章出现了明确状态变化时补 `## 已知事实`；不补 6 层模型。
4. 已有群众角色标题块：追加或更新该标题块下的“出现/提及”和“状态”。

#### 2.2 未建档角色的默认分流

如果角色在正文中出现但没有任何设定记录，按以下规则处理：

| 情况 | 默认落点 | 说明 |
|---|---|---|
| 只出现一次、只承担场景功能、没有长期名字/关系/目标 | `settings/character-setting/crowd/群众角色.md` | 默认选择 |
| 被正式命名，可能再次被提及，或对组织关系/过往事件/世界真实感有作用 | `settings/character-setting/background/{中文角色名}.md` | 轻结构 |
| 作者明确要求建档，或该角色已进入主线、会长期出场、有清晰动机/关系变化/情绪弧线 | `settings/character-setting/{中文角色名}.md` | 常驻/核心 |
| 无法判断 | 先写入 `crowd/群众角色.md`，并在归档报告列为“待确认是否升级” | 不得直接建常驻角色 |

归档阶段的新角色默认是群众角色。只有满足“明确长期重要”条件时，才能创建常驻角色文件。

#### 2.3 群众角色写入格式

写入或更新：

```text
settings/character-setting/crowd/群众角色.md
```

格式：

```markdown
## 角色名

别名：...
- 功能：...
- 出现/提及：vol-{N}-ch-{M}，...
- 状态：一次性 | 可复用 | 待确认
- 来源：vol-{N}-ch-{M}
```

如果 `crowd/群众角色.md` 不存在，先创建：

```markdown
---
aliases: [群众角色, 路人, 临时角色]
status: draft
role_tier: crowd
links: []
see_also: []
---

# 群众角色
```

#### 2.4 背景板角色写入格式

路径：

```text
settings/character-setting/background/{中文角色名}.md
```

格式：

```markdown
---
aliases: []
status: draft
role_tier: background
links: []
see_also: []
---

# 角色名

## 基础信息

## 叙事功能

## 关系

## 已知事实

## 出场/提及记录

## 来源记录
```

背景板角色不要求 6 层认知模型。缺失事实写“待补充”。

#### 2.5 常驻/核心角色写入限制

只有满足以下任一条件，归档阶段才可新建常驻角色文件：

- 作者明确要求为该角色建完整设定。
- 该角色已经连续或反复出场，并发生了可追踪的关系变化、状态变化或情绪弧线。
- 该角色是主线推动者、核心对手、重要配角、长期同行者或长期叙事视角相关人物。
- 章纲/卷纲/正文明确标注其为后续重要角色。

常驻角色路径：

```text
settings/character-setting/{中文角色名}.md
```

如果条件不足，不得为了补齐设定而创建常驻文件。

#### 2.6 常驻角色追加格式

已有常驻角色追加：

```markdown
## vol-{N}-ch-{M} 状态变更

- **位置:** 角色当前位置
- **状态:** 角色当前状态简述
- **人际关系变化:** xxx
- **能力/状态变化:** xxx
- **本幕关键台词/行为:** "..."

### 剧情履历

#### 第 {N} 卷第 {M} 章

- **行为:** {角色本幕实际做的事，含对象和结果}
- **关系变化:** {与谁的关系发生了什么变化，无则写“无明确变化”}

### 情绪弧线

#### 第 {N} 卷第 {M} 章

- **情绪状态:** 愤怒/压抑/释然/期待/恐惧/温情/决心
- **触发事件:** 触发事件描述
- **强度:** 7/10
- **弧线方向:** 上升/回落/持平/转折
- **表达方式:** 身体反应/行为/对话/环境互动
```

### Step 3: Timeline 追加

1. 提取本章关键事件（改变局势、角色认知、关系变化等）。
2. 追加到 `settings/timeline.md`：

```markdown
| 章节 | 事件 | 影响 |
|---|---|---|
| vol-{N}-ch-{M} | {一句话事件} | {对后续的影响} |
```

### Step 3.5: 数值台账更新

加载 `skills/numeric-ledger.md`，从最终正文抽取 P0/P1 数值：

1. 读取 `settings/numeric-ledger.md`，不存在则用模板创建。
2. 与已有 confirmed/proposed/conflict 数值比对。
3. 正文已归档且无冲突的关键数值，写入或更新为 `confirmed`。
4. 与既有数值冲突的，写入“冲突记录”，并在归档报告提示作者。
5. 不确定是否重要的数值只写入归档报告候选，不自动登记。

### Step 5: 正文一致性检查

归档时对最终正文做内容合规验证：

1. 内容填充稿忠实度：是否漏事件、改意义、增加未授权事件。
2. 设定合规：世界观一致、无 OOC、无题材禁忌内容、与前文连续性无断裂。
3. 章纲/内容填充关系：如果问题来自内容填充稿或章纲，写入报告，不在归档阶段直接改正文。
4. 钩子兑现：新埋钩子有 seed_text，收束钩子有明确段落，钩子分量与 payoff_plan 一致。

如有违规，标注到 status.md 或归档报告供作者下次修正，不阻断归档。

### Step 6: 归档人工精修学习

归档正文是作者已经接受的最终文本。只要存在可比较来源，就必须自动学习作者实际采用的精修方式，不需要再询问作者是否“转正”。

执行步骤：

1. 读取 `.agent/task/archive-order.md` 中的 `draft_candidate` / `source` / `adopted_candidate`；如果归档报告或 order 已明确写出来源，例如 `drafts/vol-{N}-ch-{M}-anti-ai copy.md（作者人工润色）`，直接使用该文件作为采用基线。
2. 如果没有明确来源，按本文件前文的“采用基线自动推断规则”比较同章候选；只有无法判断基线时才询问作者。
3. 对比 `采用基线 -> archives/vol-{N}-ch-{M}.md`，提取作者已经实际采用的精修技巧，写入 `.claude/memory/polish-techniques.md`，分类为 `人工精修机器润色稿技巧` 或 `人工精修正文草稿技巧`。
4. 如果存在 `contents/vol-{N}-ch-{M}-content.md`，同时对比 `contents -> archives/vol-{N}-ch-{M}.md`，提取 `内容填充稿转正文技巧`。
5. 在 `reviews/archive/vol-{N}-ch-{M}-archive-report.md` 写入 `## 人工精修学习摘要`，记录采用基线、比较来源、写入文件、技巧分类和无法学习原因。
6. 如果发现适合前置到内容填充阶段的技巧，在归档报告写入 `建议进入 content-fill-techniques.md 的候选规则`，等待作者确认后再同步到 `.claude/memory/content-fill-techniques.md`。
7. 如果正文与采用基线完全一致，也必须在归档报告中写明 `无人工精修差异，未追加 polish-techniques.md`，不得静默跳过。

本步骤不走 revision-notes 的“候选 -> 作者确认 -> 转正”流程。作者已经归档的最终正文是已接受反馈，学习结果直接进入 `.claude/memory/polish-techniques.md`。

### Step 6.5: 清理章节临时修改意见

如果存在 `.agent/revision-notes/vol-{N}-ch-{M}.md`，读取它并进入“清理章节临时修改意见”流程：

1. 将 `[keep]`、`[avoid]`、`[closed]`、仍 `[open]` 的条目分组列为候选。
2. 标注每条是“仅本章有效”还是“可能适合作为长期修改意见”。
3. 询问作者哪些条目需要转正。
4. 只有作者明确选择的条目，才可写入 `.claude/memory/writing-memory.md`、`.claude/knowledge/anti-ai.md` 或 `.claude/knowledge/permanent-memory.md`。
5. 未被选择的条目不进入长期记忆，只写入归档报告。

注意：这条限制不适用于 Step 6 的归档人工精修学习。`采用基线 -> final_archive` 和 `contents -> final_archive` 中提取出的作者实际成稿技巧，仍必须自动写入 `.claude/memory/polish-techniques.md`。

### Step 7: 动态记忆合并

将 Step 6 收集的反馈分类处理：

- 写作要求：仅在作者选择转正后追加到 `.claude/memory/writing-memory.md`。
- 反 AI 修改：仅在作者选择转正后语义合并到 `.claude/knowledge/anti-ai.md`。
- 内容填充/章纲遗漏：仅在作者选择转正后追加到 `.claude/memory/chapter-memory.md`。

注意：Step 6 已经写入的 `.claude/memory/polish-techniques.md` 不受本确认流程限制。

合并前必须展示给作者确认分类是否准确。若作者未选择转正，跳过长期记忆写入。

### Step 7.5: 报告学习结果

将完整学习结果写入 `reviews/archive/vol-{N}-ch-{M}-archive-report.md`，终端只输出本次记忆合并短摘要。

终端不要输出完整 diff、长表格、逐条重复的文件更新记录。相同文件的相同动作必须合并为一行。

### Step 8: Hooks 健康检查

归档本章后，对有钩子引用的角色执行：

- 高优先级钩子是否超过 5 章未被提及。
- 普通钩子是否超过 3 章未被提及。
- 是否连续 weak 钩子超过 3 章。
- 是否每 5 章至少有 1 个 strong 钩子。

如有异常，在 status.md 或对话中提示作者。

### Step 9: 停滞检测

检查最近 3 章是否有实质性推进：

- 核心冲突是否推进。
- 角色关系是否变化。
- 有无新信息/新悬念。

连续 3 章无实质推进，则提示作者最近 3 章推进较弱，是否需要调整节奏。

### Step 10: 卷边界检测

读 `chapters/` 目录，筛选当前卷的章节文件：

- 未全部完成：更新 status.md，`current_chapter` 前移。
- 全部完成：更新 status.md，`last_volume_completed = true`，`current_phase = review`。完整卷完成报告写入 `reviews/volume-{N}-completion.md`，终端只输出短摘要。

不要在终端逐章列出全部已归档章节；逐章列表只写入报告文件。

### Step 11: Status 推进 + 清理

- 更新 `.agent/status.md`：phase → `archive`，last_archived → 当前章号。
- 保留 `drafts/vol-{N}-ch-{M}.md` 和 `drafts/vol-{N}-ch-{M}-{mode}.md` 候选稿。
- 删除 `.agent/revision-notes/vol-{N}-ch-{M}.md`；若作者要求保留，则移动/复制为 `reviews/vol-{N}-ch-{M}-revision-notes.md`。
- 删除 `.agent/task/archive-order.md`。

## 四、验收清单

- [ ] drafts 中选定正文候选已复制归档为 `archives/vol-{N}-ch-{M}.md`。
- [ ] 已有常驻角色的状态 + 情绪弧线已更新。
- [ ] 未建档新角色没有默认创建为常驻角色；已按群众/背景板/常驻规则分流。
- [ ] 群众角色已写入或更新 `settings/character-setting/crowd/群众角色.md`。
- [ ] 背景板角色已写入或更新 `settings/character-setting/background/`，且未强制补 6 层模型。
- [ ] 只有满足长期重要条件或作者明确要求的新角色才创建常驻角色文件。
- [ ] timeline 已追加本章事件。
- [ ] numeric-ledger 已检查并更新（如本章涉及 P0/P1 数值）。
- [ ] 正文一致性检查完成。
- [ ] 人工精修学习已完成：已追加 `.claude/memory/polish-techniques.md`，或已在归档报告写明无差异/无可比较来源/无法判断基线。
- [ ] 归档报告包含 `人工精修学习摘要`。
- [ ] 本章 revision notes 已读取并完成清理询问。
- [ ] 只有作者选择转正的修改意见进入长期记忆；未选择条目只写入归档报告。
- [ ] hooks 健康检查已执行。
- [ ] 停滞检测已执行。
- [ ] 卷边界检测已执行，报告已输出。
- [ ] status.md 已推进。
- [ ] drafts/ 正文草稿和润色稿候选已保留。
- [ ] order 文件已清理。

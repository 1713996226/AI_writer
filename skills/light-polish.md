---
name: light-polish
description: 可选正文后润色 SOP——支持 light / anti-ai / two-agent 三种模式，默认推荐 anti-ai，不改事件不覆盖原稿
---

# light-polish skill

## Authoritative polish memory inputs

This skill is the authoritative execution SOP for prose polishing. Do not rely on `style-polisher.md` being loaded in the same run.

Before polishing, read the following style memory files when they exist:

1. `.claude/memory/polish-techniques.md`
2. `.claude/knowledge/anti-ai.md`
3. `.claude/knowledge/writer-style.md`
4. `settings/writing-style.md`

`polish-techniques.md` records reusable techniques learned from the author's archived manual revisions. It is a long-term polish memory, not a revision-notes file, and its entries do not require per-entry confirmation before use. Apply it in all modes, including the default `anti-ai` mode. Use it for sentence rhythm, dialogue naturalization, anti-AI cleanup, paragraph shaping, and content-fill-to-prose conversion.

Priority:

1. Current chapter revision notes, if present, override general style memory for this chapter.
2. `polish-techniques.md` provides observed author-specific transformation habits.
3. `anti-ai.md` provides general anti-AI cleanup rules.
4. `writer-style.md` and `settings/writing-style.md` provide broader style preferences.

Terminal summary must include one line stating whether `.claude/memory/polish-techniques.md` was read, missing, or intentionally skipped by explicit author instruction.

## 定位

正文后润色是可选流程，不属于强制主链路。它用于 writer 已生成保真正文后，进一步处理 AI 腔、说明句残留、人物声音、段落呼吸和场面质感。

默认不覆盖原始草稿。根据模式输出 `drafts/` 下的独立文件：

- `light` → `drafts/vol-{N}-ch-{M}-light.md`
- `anti-ai` → `drafts/vol-{N}-ch-{M}-anti-ai.md`
- `two-agent` → `drafts/vol-{N}-ch-{M}-two-agent.md`

普通“润色/润色正文/二次润色”没有指定模式时，默认执行 `anti-ai`，输出 `drafts/vol-{N}-ch-{M}-anti-ai.md`。

禁止自由命名和旧命名：不得输出 `drafts/vol-{N}-ch-{M}-polished.md`、`*.style-polished.md`、`*.anti-ai-polished.md`、`*.two-agent-polished.md`，不得输出到 `archives/`。如果 order 指定了这些路径，必须 STOP 并要求 novel-agent 重写 order。

作者确认满意后，才由作者或后续归档流程决定是否采用润色稿。`archives/` 只保存归档后的定稿。

## 模式选择

### anti-ai（默认推荐）

稳健日常润色。目标是去掉 AI 腔、说明句、模板句和机械解释，同时尽量保持原文结构。

适用：

- 日更正文的常规二润。
- 原稿剧情顺序已经正确，但语言像“填充稿转写”。
- 想提升可读性，又不想冒结构漂移风险。

### two-agent（深度润色）

增强型二润。分两步处理：

1. **去油编辑**：删除解释支架、总结句、模板连接词、直白心理标签。
2. **血肉编辑**：补足同一事件内部的身体摩擦、微感官、停顿、动作阻力和生活噪声。

适用：

- 重点章节。
- 战斗高潮、情感爆点、卷末章。
- 作者愿意承担更高的改写幅度，并愿意人工复查。

### light（备用）

保守轻修。只处理明显说明句和局部节奏，不主动增加质感。

适用：

- 作者只想小修。
- anti-ai 模式改得过多时回退。

### three-agent（禁用）

不得启用三段式“结构爆破”流程。测试结论显示该模式容易破坏已有结构、节奏和事件保真，不进入稳定工作流。

## 输入边界

必须读取：

1. 当前未润色正文草稿：`drafts/vol-{N}-ch-{M}.md`
2. 当前章 revision notes：`.agent/revision-notes/vol-{N}-ch-{M}.md`（如存在）
3. `settings/writing-style.md`（如存在）
4. `.claude/knowledge/anti-ai.md`（如存在）
5. `.claude/knowledge/writer-style.md`（如存在）

允许读取：

- `contents/vol-{N}-ch-{M}-content.md`，仅用于自检是否误改事件，不作为扩写来源。

禁止读取：

- `chapters/`
- `volumes/`
- `reviews/vol-{N}-ch-{M}-event-suggestions.md`
- `settings/world-setting.md` 全文
- `settings/character-setting/` 全文
- `temp/`，除非作者明确点名

## 通用硬约束

- 不新增事件。
- 不删除事件。
- 不提前、延后、合并事件。
- 不改变关键台词含义。
- 不改变关键数值。
- 不新增设定、背景、人物关系、胜负逻辑。
- 不把读者体验解释写进正文。
- 不把内容填充稿、prompt、reader、revision notes 等术语写进正文。
- 不为了文采牺牲清晰度。
- 不输出润色说明、标题、评分或阶段报告到正文文件。

## anti-ai 模式执行法

先做一轮“AI 腔命中扫描”，内部标记但不写入正文：

1. 解释性残留：
   - “这说明……”
   - “目的很明确……”
   - “气氛明显……”
   - “传达的意思很清楚……”
   - “这个动作比任何语言都更能说明……”
2. 模板连接：
   - “总之”
   - “与此同时”
   - “不仅如此”
   - “值得注意的是”
   - “毫无疑问”
   - “不可否认”
   - “显而易见”
3. 对称解释句：
   - “不是……而是……”
   - “没有……只是……”
   - “与其说……不如说……”
4. 通用身体模板：
   - “瞳孔一缩”
   - “呼吸一滞”
   - “心跳加速”
   - “后背发凉”
   - “嘴角勾起”
5. 段尾总结：
   - 主题升华
   - 角色顿悟
   - 作者替读者解释情绪
   - “命运/齿轮/新的篇章”式模板收束

改写原则：

- 用动作、物件、停顿、触觉、听觉、错位关注替代抽象情绪判断。
- 对话不要每句都解释语气；让角色通过回避、打断、答非所问和专业观察显露状态。
- 战斗段保留推进速度；只补能服务压迫感的身体阻力和环境反馈。
- 日常段保留生活噪声；不要把所有话都写成剧情说明。
- 只在同一事件内部调整句子、段落和细节密度。

## two-agent 模式执行法

### Step 1：去油编辑

目标：删掉解释支架，让正文先变干净。

- 删除说明性总结句。
- 删除读者导读句。
- 删除机械连接词。
- 把直白情绪标签改成动作或对话缝隙。
- 把过度解释的设定句压缩为角色当下能接触到的结果。

### Step 2：血肉编辑

目标：在不改事件的前提下增加现场阻力。

- 动作场面可加入同一事件内的脚步、重心、痛感、武器重量、视线受阻、呼吸断点。
- 对话场面可加入停顿、避让、误解、接不上话、手头小动作。
- 日常场面可加入轻微生活噪声，如垃圾袋、椅子、脑机舱、桌面、饮料瓶等已有场景物件。
- 每个新增细节必须服务当前动作、情绪或人物声音，不得产生新剧情结果。

## light 模式执行法

- 只删除明显说明句。
- 只微调机械句式。
- 只做少量段落合并或拆分。
- 不主动增加感官和生活噪声。

## 推荐工作方式

优先按场景分段处理，而不是一次性重写全章。

每个场景执行：

1. 识别本场景的情绪目标。
2. 标出说明性残留和机械句式。
3. 根据 mode 选择改写强度。
4. 自检关键事件是否仍在、顺序是否仍一致。

## 输出格式

根据 mode 写入对应输出文件：

- `light`：`drafts/vol-{N}-ch-{M}-light.md`
- `anti-ai`：`drafts/vol-{N}-ch-{M}-anti-ai.md`
- `two-agent`：`drafts/vol-{N}-ch-{M}-two-agent.md`

若 mode 缺失，按 `anti-ai` 处理。若 output 缺失、与 mode 不匹配、指向 `archives/`，或使用 `polished` 等非标准命名，停止执行，不写文件。

文件只包含正文，不包含二润说明、检查清单、标题外说明。

终端回复只输出：

- 使用模式
- 输入草稿路径
- 输出润色稿路径
- 是否发现无法处理的问题
- 建议作者重点检查的 3 个位置以内

不要在终端打印完整正文。

## 完成后自检

- [ ] 是否保留原草稿全部事件。
- [ ] 是否没有新增原草稿没有的新信息。
- [ ] 是否删除或弱化了说明性残留。
- [ ] 是否改善了主要角色声音。
- [ ] 是否改善了战斗/对话/收尾的节奏。
- [ ] 是否按 mode 输出到 `drafts/` 独立文件，没有覆盖 `drafts/vol-{N}-ch-{M}.md` 原草稿。
- [ ] 是否没有生成 `*-polished.md`、`*.style-polished.md`、`*.anti-ai-polished.md`、`*.two-agent-polished.md` 等非标准润色稿。
- [ ] 是否没有启用 three-agent / 结构爆破。

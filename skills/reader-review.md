---
name: reader-review
description: 正文 reader SOP——合并一致性检查与阅读体验评审
---

# reader-review skill

## 流程概览

```text
Step 1: 确定评审目标
Step 2: 读取正文与内容填充稿
Step 3: 内容填充稿一致性检查
Step 4: 阅读体验评审
Step 5: 输出 reader-review 报告
```

## 进入门禁

| 检查项 | 操作 |
|---|---|
| 评审对象存在？ | 默认按 `drafts/vol-{N}-ch-{M}-two-agent.md` → `drafts/vol-{N}-ch-{M}-anti-ai.md` → `drafts/vol-{N}-ch-{M}-light.md` → `drafts/vol-{N}-ch-{M}.md` → `archives/vol-{N}-ch-{M}.md` 查找；全缺失 → STOP |
| `contents/vol-{N}-ch-{M}-content.md` 存在？ | 不存在 → STOP |
| `settings/genre-setting.md` 存在？ | 不存在 → 按通用网文体验评估 |

不读取 `reviews/vol-{N}-ch-{M}-event-suggestions.md`。事件建议文件只服务于内容填充阶段和作者决策，不是正文事实源。

## Step 1: 确定评审目标

若作者指定卷号和章号，评审指定章节。否则从 `.agent/status.md` 读取当前章节。

评审对象选择优先级：

1. 作者显式指定的正文路径。
2. `drafts/vol-{N}-ch-{M}-two-agent.md`。
3. `drafts/vol-{N}-ch-{M}-anti-ai.md`。
4. `drafts/vol-{N}-ch-{M}-light.md`。
5. `drafts/vol-{N}-ch-{M}.md`。
6. `archives/vol-{N}-ch-{M}.md`。

`archives/` 中的文件视为已归档定稿，不再作为未归档候选默认来源；仅在 drafts 候选缺失或作者显式指定时评审。

非标准润色稿不参与默认评审，包括 `drafts/vol-{N}-ch-{M}-polished.md`、`*.style-polished.md`、`*.anti-ai-polished.md`、`*.two-agent-polished.md`。如果作者显式指定这类文件，报告必须标注“非标准流程产物”，并建议改用标准 style-polisher 输出重跑。

## Step 2: 读取上下文

| 文件 | 用途 |
|---|---|
| `contents/vol-{N}-ch-{M}-content.md` | 正文事实源 |
| `drafts/vol-{N}-ch-{M}.md` / `drafts/vol-{N}-ch-{M}-anti-ai.md` / `drafts/vol-{N}-ch-{M}-two-agent.md` / `drafts/vol-{N}-ch-{M}-light.md` / `archives/vol-{N}-ch-{M}.md` | 评审对象 |
| `settings/genre-setting.md` | 题材读者预期 |
| `settings/writing-style.md` | 文风和反 AI 倾向 |
| `.agent/revision-notes/vol-{N}-ch-{M}.md` | 避免重复提出同一问题 |
| `settings/numeric-ledger.md` | P0/P1 数值一致性 |

## Step 3: 内容填充稿一致性检查

逐条对照内容填充稿画面/事件编号：

| 检查项 | 标准 | 处理 |
|---|---|---|
| 画面/事件覆盖 | 每个画面/事件编号在正文中可识别 | 漏项写入“正文阶段可修” |
| 画面/事件顺序 | 正文顺序与编号顺序一致 | 乱序写入“正文阶段可修” |
| 画面事实/事件内容 | 核心动作、因果、结果不变 | 改义写入“正文阶段可修” |
| 关键台词 | 含义不变 | 改义写入“正文阶段可修” |
| 关键数值 | 与内容填充稿和 numeric-ledger 一致 | 冲突写入数值问题 |
| 新增事件 | 无未授权新事件 | 标记作者决策或删除建议 |
| 合并事件 | 合并后仍可识别各事件 | 不可识别则建议拆开 |
| 场景连接 | 只连接连续地点或同一地点相邻场景 | 违规写入正文阶段可修 |

结构性问题分类：

- 如果问题来自正文润色擅自改动 → 写入 revision notes，交给 writer 修。
- 如果问题来自内容填充稿本身事件不足、因果不足、场景缺过桥 → 标记“退回内容填充阶段”。
- 如果需要新增、提前、延后、合并、删除事件 → 标记“退回内容填充阶段/作者确认”，不得让 writer 直接执行。

## Step 4: 阅读体验评审

评估以下维度：

1. 节奏：是否顺滑，是否有拖沓或跳跃。
2. 情绪：情绪转折是否可感，是否硬拐。
3. 对话：是否像人说话，是否信息说明味太重。
4. 场景连接：连续地点/同一地点连接是否自然。
5. 人物状态：是否稳定，是否出现 OOC。
6. 爽点/悬念：是否兑现内容填充稿预期的读者获得感。
7. AI 腔：疲劳词、模板句、解释性引导、重复句式。
8. 信息密度：是否某段明显过长、过短、过密或过空。

长度处理规则：

- 不设置硬性字数门槛。
- 不因字数不足或超长直接判失败。
- 只指出“某段可能过长/过短/信息密度异常”，并说明影响和建议。

## Step 5: 输出报告

完整报告写入 `reviews/vol-{N}-ch-{M}-reader-review.md`。终端只输出 10 行以内摘要。

报告格式：

```markdown
# 第{N}卷第{M}章 Reader Review：《{title}》

## 评审对象

- path:
- type: draft / anti-ai / two-agent / light / archived

## 1. 内容填充稿一致性检查

### 结论

- 画面/事件顺序：
- 事件覆盖：
- 新增/删除/改义：
- 关键台词/数值：

### 事件核对表

| 画面/事件编号 | 状态 | 正文依据 | 问题 |
|---|---|---|---|

## 2. 阅读体验评审

### 节奏
### 情绪
### 对话
### 场景连接
### 人物状态
### 爽点/悬念
### AI 腔
### 信息密度与段落长短建议

## 3. 问题分流

### 退回内容填充阶段

- ...

### 正文阶段可修

- ...

### 作者决策

- ...

## 4. 建议写入 revision notes

- [open] ...
- [avoid] ...
- [keep] ...
```

若需要修改，同时创建或更新 `.agent/revision-notes/vol-{N}-ch-{M}.md`。不要重复写入已存在的问题。

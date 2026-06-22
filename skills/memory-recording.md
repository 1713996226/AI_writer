---
name: memory-recording
description: 写作记忆记录 SOP——捕获、记录、压缩，各 agent 在互动中实时写入，updater 兜底清理
---

# 写作记忆记录 skill

## 流程

捕获时机 → 记录 → 兜底清理

## 修改意见入口硬规则

“修改意见”指作者或 reader 对当前章章纲、prompt、内容填充稿、正文提出的写法、风格、节奏、表达、避雷、保留项等要求。

修改意见不得在日常评审、改稿、归档 diff 中自动写入永久记忆。添加修改意见只有三种合法入口：

1. **初始化时生成永久修改意见**：项目初始化/基础设定阶段，作者确认后写入长期记忆或知识。
2. **作者直接下命令添加永久修改意见**：例如“把这条作为永久规则记住”，由 updater 按 setting-update-order 执行。
3. **清理章节临时修改意见时转正**：归档/清理 `.agent/revision-notes/vol-{N}-ch-{M}.md` 时，updater 先列出候选，询问作者哪些要转正；只有作者选择的条目才能写入长期记忆或知识。

除此之外，当前章修改意见一律写入 `.agent/revision-notes/vol-{N}-ch-{M}.md`，不得直接进入 `.claude/memory/`、`.claude/knowledge/anti-ai.md` 或 `.claude/knowledge/permanent-memory.md`。

## 1. 捕获时机

以下情况视为需要记录的反馈：

| 时机 | 判断标准 | 示例 |
|------|---------|------|
| 作者明确否定 | 作者说"不对""不好""不是这样"并给出替代方向 | "这个冲突太抽象了，写不出具体场景" |
| 作者主动提出规则 | 作者说"以后都这样""记住这个" | "这类场景不要用视觉描写，用触觉" |
| 作者修正已接受内容 | 作者回头修改已确认的产出 | 章纲确认后作者说"改成 XXX 更合理" |
| 作者提供正例 | 作者说"这就对""就是这样"或指着参考材料说"要这个效果" | "这个情绪递进就很好，以后这类保持" |

**不作为记忆的记录：**
- 作者临时随口反问（"可以吗？""你觉得呢？"）
- 纯功能性的操作确认（"格式对吗？""文件写好了吗？"）
- 作者已明确表示"先这样写着，后面再说"

## 2. 记录

### 2.1 记录主体

各 agent 在对话中直接追加 `memory/` 下对应文件：

| agent | 写入文件 | 追加方式 |
|-------|---------|---------|
| volume-planner | volume-memory.md | 作者确认/修正后立即追加 |
| chapter-planner | chapter-memory.md | 作者确认/修正后立即追加 |
| prompt-crafter | prompt-memory.md | 作者确认/修正后立即追加 |
| content-fill workflow | `.agent/revision-notes/vol-{N}-ch-{M}.md` | 当前章事件结构建议经作者确认后先入临时 notes，不直接写长期 memory |
| writer | `.agent/revision-notes/vol-{N}-ch-{M}.md` | 当前章修改意见先入临时 notes，不直接写长期 memory |
| style-polisher | `.agent/revision-notes/vol-{N}-ch-{M}.md` | 当前章二润意见先入临时 notes，不直接写长期 memory |
| reader | `.agent/revision-notes/vol-{N}-ch-{M}.md` | 评审问题和作者反馈先入临时 notes，不直接写长期 memory |
| updater | 全部 | 兜底清理时写入遗漏项 |
| novel-agent | 全部 | 调度子 agent 时同步已积累的记忆 |

### 2.2 记录时机

收到可记录的反馈后，**在当前对话结束前完成追加**。不要在对话中途中断去做记录——等当前步骤完成后再写。

### 2.3 记录格式

严格按 `memory-format-spec.md` 的条目格式。关键原则：

- **原文**保留作者说法的关键词，不要过度转写
- **结论**必须是可操作的指引，不是空话
  - ✅ "核心冲突必须有具体的对抗方，不能用'命运''社会'等抽象概念"
  - ❌ "冲突要写得具体"（太泛）
- **场景**描述触发条件
  - ✅ "定核心冲突时，作者认为对抗力量太虚"
  - ❌ "卷纲讨论"（太泛）

### 2.4 查重

追加前查重：同一文件内已有相似的条目，且结论和场景一致 → 跳过不追加。仅当新反馈与已有条目结论不同或适用场景不同时才追加。

### 2.5 自动摘要

单个文件条目超过 50 条 → 标记 `(compressed)`，由 updater 在处理时压缩：
- 保留最近 30 条完整条目
- 其余条目按（领域+类型）分组，每组压缩为 1 条摘要条目，标注 `(compressed.YYYY-MM-DD)`

## 3. 兜底清理

novel-agent 在子 agent 任务完成后，调度 updater 执行记忆兜底。注意：兜底清理不得把章节临时修改意见自动转正。

1. 读所有 memory 文件，检查条目格式是否正确（必填字段缺失 → 补或删）
2. 超过 50 条的文件执行压缩
3. 结合 §4 处理非修改意见类长期记忆
4. 如果需要处理章节临时修改意见，必须进入“清理章节临时修改意见”流程，由作者选择哪些条目转正

## 4. 永久记忆管理

### 4.1 使用追踪

各 agent 在引用记忆条目时递增 `use_count`：

- agent 读取 memory 文件后，对**实际应用到产出中**的每条记忆，递增 `use_count` +1 并更新 `last_used`
- 同一写作环节内（同一篇章纲/提示词/正文），多次引用同一条目只计 1 次
- 不需要在对话中途去改计数——在 agent 结束当前步骤前统一更新

### 4.2 晋升流程（updater 执行）

读 `memory/*.md`，对每条条目：

```
if entry.use_count >= 4 and entry 不是章节修改意见:
    1. 从 memory/*.md 移除该条目
    2. 追加到 knowledge/permanent-memory.md
       → 保留全部原始字段
       → 追加行 `[promoted YYYY-MM-DD]`
    3. 记录晋升日志（条目摘要 + 晋升日期）
```

晋升条件确认：
- `use_count >= 4` 且结论清晰可复用
- 与 permanent-memory.md 已有条目不冲突（相同结论但场景不同则合并场景描述）
- 不是从当前章 revision notes 自动提取的修改意见；修改意见只能通过“清理临时修改意见时作者选择”转正

### 4.3 降级流程（updater 执行）

读 `knowledge/permanent-memory.md`，对每条条目：

```
if entry.last_used 在本次 sweep 中未更新:
    entry.skip_count = (entry.skip_count or 0) + 1

if entry.skip_count >= 3:
    1. 标记该条目为待移除候选
    2. 展示给作者确认："条目「{摘要}」已连续 3 个周期未被引用，是否移除？"
    3. 作者确认 → 删除条目
    4. 作者否决 → 重置 skip_count = 0
```

> 首次加入永久记忆时初始化 `skip_count: 0`。

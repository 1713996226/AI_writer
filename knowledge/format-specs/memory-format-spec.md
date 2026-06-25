# 写作记忆格式规范

## 用户精修学习的候选来源规则

归档人工精修学习不属于 revision-notes 的“候选 -> 作者确认 -> 转正”流程。作者已经人工修改并归档的最终正文是已确认事实；只要存在可比较来源，updater 必须自动学习并写入 `.claude/memory/polish-techniques.md`。

- updater 先读取 order 中显式指定的采用来源；若未指定，则比较同章多个候选稿与最终归档稿的相似度，自动推断人工精修基线。
- 自动推断阈值：最高相似度至少 75%，且领先第二名至少 5 个百分点；否则必须询问作者确认采用基线。这里的确认只用于确定比较来源，不用于确认是否学习。
- `采用基线 -> final_archive` 产生 `人工精修机器润色稿技巧` 或 `人工精修正文草稿技巧`。
- `contents -> final_archive` 产生 `内容填充稿转正文技巧`。
- `未润色正文 -> final_archive` 可产生 `最终成稿偏好`。
- `ai-polish-baseline -> final_archive` 只作为可选补充，不能覆盖采用基线推断。
- 学习摘要必须写入归档报告；可复用技巧必须自动追加到 `.claude/memory/polish-techniques.md`。
- `.claude/memory/polish-techniques.md` 是人工精修技巧专用长期记忆入口。重复出现且极少被违背的条目，可在后续整理时晋升到 `.claude/knowledge/anti-ai.md` 或 `.claude/knowledge/writer-style.md`；晋升才需要作者确认。
- `.claude/memory/content-fill-techniques.md` 是内容填充阶段专用白名单。content-filler 读取后完整应用其中所有规则，但不得直接读取 `polish-techniques.md`。
- 从 `polish-techniques.md` 到 `content-fill-techniques.md` 必须是筛选复制/提炼：只有会影响叙事大方向的规则，经作者确认后才进入内容填充白名单。

> 写作记忆系统：`memory/` 下为动态记忆（按阶段分 4 个文件），`knowledge/` 下为永久记忆（晋升后的高频条目）。每个条目记录作者在写作过程中提供的正反反馈，供后续流程参考。
>
> 章节修改意见例外：针对当前章章纲、prompt、正文的修改意见先进入 `.agent/revision-notes/vol-{N}-ch-{M}.md`，不得通过日常记录或 use_count 自动晋升为永久记忆。

---

## 一、文件结构

```
.claude/
├── memory/                          # 动态记忆（各环节实时记录）
│   ├── volume-memory.md             # 卷纲环节记忆
│   ├── chapter-memory.md            # 章纲环节记忆
│   ├── prompt-memory.md             # 提示词环节记忆
│   ├── writing-memory.md            # 正文写作环节记忆
│   ├── polish-techniques.md         # 归档人工精修学习总池
│   └── content-fill-techniques.md   # 内容填充阶段专用白名单
│
└── knowledge/
    └── permanent-memory.md          # 永久记忆（从 memory/ 晋升的高频条目）
```

## 二、文件头

每个文件以元信息头部开头：

```markdown
# {阶段}写作记忆

> {用途描述}

**相关 Agent:** {agent 列表}
**相关 Skill:** {skill 列表}

---

## 条目列表
```

## 三、条目格式

每条记忆包含以下字段：

| 字段 | 必填 | 说明 |
|------|------|------|
| **阶段** | 是 | 来源阶段：卷纲 / 章纲 / 提示词 / 正文 |
| **类型** | 是 | 正面案例 / 反面案例 / 规则 |
| **领域** | 是 | 该阶段下的细分领域（见下文各文件 §四） |
| **原文** | 是 | 作者反馈原文摘要，保留关键语句 |
| **结论** | 是 | 提炼为可复用的规则或操作指引 |
| **场景** | 是 | 什么情况下这条规则适用 |
| **来源** | 是 | 触发本次记录的 Agent |
| **日期** | 是 | YYYY-MM-DD |

完整写法：

```markdown
### {序号}. {类型}：{一句话摘要}

- **阶段:** {阶段名}
- **类型:** {正面案例|反面案例|规则}
- **领域:** {领域}
- **原文:** {作者反馈原文摘要}
- **结论:** {提炼的规则}
- **场景:** {适用条件}
- **来源:** {agent 名}
- **日期:** {YYYY-MM-DD}
- **use_count:** {引用次数，晋升用}
- **last_used:** {YYYY-MM-DD，最近引用日期}
```

> `use_count` 和 `last_used` 用于追踪条目使用频率，由 agent 在引用时递增，updater 在兜底时据此执行晋升/降级。

## 四、条目生命周期

```
memory/ 条目 ──use_count >= 4──→ knowledge/permanent-memory.md
permanent-memory.md 条目 ──连 3 次 sweep 未使用──→ 标记待移除 → 作者确认后删除
```

章节修改意见不走上面的自动晋升链路。永久修改意见只有三种入口：

1. 初始化时生成并由作者确认。
2. 作者直接下命令添加永久修改意见。
3. 清理章节临时修改意见时，作者选择某些条目转正。

归档人工精修学习不属于“清理章节临时修改意见”的确认流程。updater 可在归档时比较选定的 `drafts/vol-{N}-ch-{M}.md` / `drafts/vol-{N}-ch-{M}-{mode}.md` 候选稿、`contents/vol-{N}-ch-{M}-content.md` 与最终归档正文，自动提取作者实际采用的精修技巧，并写入 `.claude/memory/polish-techniques.md`。这些条目应记录来源章节、比较文件和技巧分类。后续只有当某些技巧多次出现、极少被违背，并准备晋升到 `.claude/knowledge/anti-ai.md` 或 `.claude/knowledge/writer-style.md` 时，才需要作者确认。

如果归档学习发现某条技巧适合内容填充阶段，例如场面搭建、信息组织、动作链、情绪触发、任务道具化、调查流程、战斗逻辑、机制呈现，updater 只能在归档报告中列为 `建议进入 content-fill-techniques.md 的候选规则`。只有作者确认后，才能把该规则复制/提炼到 `.claude/memory/content-fill-techniques.md`。后续多章验证稳定后，可再由作者确认晋升到 `.claude/knowledge/content-fill-style.md`。

### 4.1 晋升条件（memory → permanent）

| 条件 | 说明 |
|------|------|
| use_count >= 4 | 该条记忆已被不同 agent/环节引用 4 次以上，且不是章节临时修改意见 |
| 结论清晰可复用 | 晋升前确认结论是通用规则而非一次性场景 |
| 无冲突 | 与已有永久记忆无矛盾 |

晋升操作：从 `memory/*.md` 移除该条目，追加到 `knowledge/permanent-memory.md`，保留所有原始字段 + `[promoted YYYY-MM-DD]` 标记。

### 4.2 降级条件（permanent → 移除）

| 条件 | 说明 |
|------|------|
| 连续 3 次 sweep 中 `last_used` 未更新 | 3 个写作周期内无任何 agent 引用该条目 |
| 作者确认 | 移除前询问作者确认 |

降级操作：展示给作者确认后删除条目。如果作者认为仍有价值，重置 `skip_count = 0` 保留。

### 4.3 使用追踪规则

- agent 在引用某条记忆并应用到产出后，递增该条目的 `use_count` 并更新 `last_used`
- 同一写作环节内多次引用同一条目只计 1 次（防止同环节刷计数）
- updater sweep 时检查 `last_used`，跨环节未更新则累加 `skip_count`

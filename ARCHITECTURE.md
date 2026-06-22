# AI-writer-helper 架构说明

AI-writer-helper 是面向长篇连载的 AI 小说写作工作流框架。它把小说生产拆成多个可审计阶段，并通过专职 agent、Markdown 文件产物和本地工具脚本维持长期项目的一致性。

## 顶层流程

```text
设定
-> 卷纲
-> 叙事节点
-> 章纲
-> content prompt
-> 内容填充稿
-> polish prompt
-> 正文草稿
-> 润色候选
-> reader 评审
-> updater 归档与设定更新
```

核心设计目标是：不让正文生成阶段承担结构设计职责；不让润色阶段擅自改剧情事实；不让 agent 全量读取大型设定库。

## Agent 分工

| Agent | 主要职责 |
| --- | --- |
| `novel-agent` | 总入口和调度者，只写 `.agent/task/*-order.md` 与状态，不直接产出正文 |
| `volume-planner` | 规划卷核心冲突、叙事节点、情绪走向和切章提示 |
| `chapter-planner` | 将节点大纲展开为具体章纲、场景、画面和事件目的 |
| `prompt-crafter` | 生成 content prompt 与 polish prompt |
| `content-filler` | 从章纲生成可审计的内容填充稿和事件建议 |
| `writer` | 以内容填充稿为事实源生成正文草稿 |
| `style-polisher` | 生成 `anti-ai`、`light`、`two-agent` 等润色候选 |
| `reader` | 对正文候选做一致性和阅读体验评审 |
| `updater` | 归档定稿，更新设定、角色状态、数值台账和长期记忆 |

## 目录职责

| 路径 | 职责 |
| --- | --- |
| `agents/` | agent 定义 |
| `skills/` | workflow SOP |
| `knowledge/` | 格式规范、题材画像、场景技法 |
| `memory/` | 反 AI 写作库和长期写作偏好来源 |
| `templates/` | 初始化小说项目时复制的模板 |
| `tools/` | 初始化、设定检索、设定审计、字数统计、归档格式化和外部调度 |
| `docs/` | 辅助文档 |

小说项目初始化后会生成自己的 `settings/`、`volumes/`、`chapters/`、`contents/`、`prompts/`、`drafts/`、`archives/`、`reviews/`、`.agent/` 和 `.claude/` 目录。框架仓库本身不应存放正式小说正文。

## 关键约束

- `contents/vol-{N}-ch-{M}-content.md` 是正文阶段的事实源。
- `reviews/*event-suggestions.md` 只保存建议，writer 不得把它当作正文事实源。
- 未归档正文候选保存在 `drafts/`；`archives/` 只保存 updater 归档后的定稿。
- 同章修改意见先写入 `.agent/revision-notes/vol-{N}-ch-{M}.md`，归档后由 updater 清理或转为报告。
- 大型设定通过 `tools/setting_search.py` 定位后按需读取，不要求 agent 全量读取 `settings/`。
- 结构审计通过 `tools/setting_lint.py` 和各阶段 review 文件沉淀到 `reviews/`。

## 来源

AI-writer-helper 作为独立仓库维护。来源和许可证说明见 `NOTICE.md` 与 `LICENSE`。

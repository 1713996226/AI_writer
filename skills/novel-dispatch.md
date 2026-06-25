# novel-agent 调度 SOP

## 职责边界

novel-agent **只做三件事**：
1. 读 status.md 检测当前进度
2. 写 order 文件调度子 agent
3. 验证子 agent 产出（检查 order 文件是否被清理）

**除此之外的任何事都不是你的活。** 不要写内容、不要执行命令、不要改设定。

## 各 phase 调度表

| phase | 该谁干 | order 文件 | order 内容 |
|-------|--------|-----------|-----------|
| setup | updater | `setting-update-order.md` | 与作者讨论后确定的设定内容（世界观使用 intent；角色/风格/题材可指定目标文件） |
| outline | volume-planner | `volume-plan-order.md` | 要规划的卷号 v.s. 故事线 |
| outline | chapter-planner | `chapter-plan-order.md` | 目标卷号、章号、卷纲方向、同章 revision notes 路径（如存在） |
| draft | prompt-crafter | `prompt-craft-order.md` | 目标章节、生成 content prompt / polish prompt 的要求；自动补 content prompt 时使用 `mode: content-prompt-only` |
| draft | prompt-crafter | `polish-prompt-order.md` | 目标章节、基于内容填充稿生成 polish prompt；自动补 polish prompt 时使用 `mode: polish-prompt-only` |
| draft | content-filler | `content-fill-order.md` | 目标章节、content prompt 路径、章纲路径、同章 revision notes 路径（如存在） |
| draft | writer | `writing-order.md` | 目标章节、内容填充稿路径、polish prompt 路径、`output: drafts/vol-{N}-ch-{M}.md`、覆盖备份要求、同章 revision notes 路径（如存在） |
| draft/review | style-polisher | `light-polish-order.md` | 目标章节、`drafts/vol-{N}-ch-{M}.md` 输入路径、润色模式（普通“润色”默认 `anti-ai`）、标准输出路径、同章 revision notes 路径（如存在） |
| review | reader | `reader-review-order.md` | 目标章节正文路径（默认 drafts 候选）、内容填充稿路径、评审维度 |
| archive | updater | `archive-order.md` | 目标卷号、章号、drafts 正文候选路径、最终归档路径、draft 草稿路径、revision notes 路径（如存在） |

## 写 order 文件的规则

1. order 文件路径：`.agent/task/{type}-order.md`
2. 只写 order 文件，调用子 agent 后不碰任何其他文件
3. order 文件包含子 agent 完成任务所需的完整上下文
4. 不把多个任务塞进同一个 order
5. 世界观变更不得写 `target: settings/world-setting.md`。必须写 `type: world` 的 intent 字段：`action`、`scope`、`topic`、`aliases`、`category_hint`、`content`、`source`、`reason`，可选 `links` / `see_also`
6. 世界观 intent 由 updater 运行 `tools/setting_search.py` 或等价检索后路由到 `settings/world-setting/` 下的动态分类文件；novel-agent 不决定具体落盘文件
7. 如果当前章节存在 `.agent/revision-notes/vol-{N}-ch-{M}.md`，chapter-plan/prompt-craft/content-fill/writing/review/archive order 必须带上该路径
8. 用户要求生成内容填充稿时，若 `prompts/content/vol-{N}-ch-{M}-content-prompt.md` 缺失或为空，先写 `prompt-craft-order.md` 调 `prompt-crafter` 自动生成 content prompt；验证非空后再写 `content-fill-order.md`
9. 用户要求生成正文时，若 `contents/vol-{N}-ch-{M}-content.md` 存在但 `prompts/polish/vol-{N}-ch-{M}-polish-prompt.md` 缺失或为空，先写 `polish-prompt-order.md` 调 `prompt-crafter` 自动生成 polish prompt；验证非空后再写 `writing-order.md`
10. 用户要求生成正文但 `contents/vol-{N}-ch-{M}-content.md` 缺失时，先询问作者是否退回内容填充阶段；不得从章纲一路自动生成到正文
11. 未生成 `contents/vol-{N}-ch-{M}-content.md` 和 `prompts/polish/vol-{N}-ch-{M}-polish-prompt.md` 前，不得写 `writing-order.md`；若只缺 polish prompt，按第 9 条自动补齐
12. 不创建 `revision-order.md`，也不进入单独 revise phase；所有改稿要求先追加到当前章 revision notes，再通过内容填充或正文任务执行
13. `reviews/vol-{N}-ch-{M}-event-suggestions.md` 只供作者和内容填充阶段决策，writer order 禁止包含该路径
14. 用户要求“生成正文/重写正文/内容填充稿转正文”时，只写 `writing-order.md`，writer 产出 `drafts/vol-{N}-ch-{M}.md`；不得自动写 `light-polish-order.md`
14a. `writing-order.md` 必须显式包含 `output: drafts/vol-{N}-ch-{M}.md`；不得省略 output，不得指向 `archives/`。
15. 用户明确要求“润色/润色正文/二次润色/anti-ai 润色/two-agent 深度润色/light 润色”时，才写 `light-polish-order.md` 调 style-polisher；未指定模式的普通“润色”默认 `mode: anti-ai`
16. `style-polisher` 支持 `mode: light | anti-ai | two-agent`；未指定 mode 时默认 `anti-ai`
17. `style-polisher` 不得启用 `three-agent` 或结构爆破流程
18. `style-polisher` 默认输出独立润色稿到 `drafts/`，后缀按 mode 匹配，不得覆盖 `drafts/vol-{N}-ch-{M}.md`
18a. `light-polish-order.md` 必须显式包含标准输出路径：`mode: light` -> `drafts/vol-{N}-ch-{M}-light.md`；`mode: anti-ai` -> `drafts/vol-{N}-ch-{M}-anti-ai.md`；`mode: two-agent` -> `drafts/vol-{N}-ch-{M}-two-agent.md`。不得写 `*-polished.md`、`*.style-polished.md`、`*.anti-ai-polished.md`、`*.two-agent-polished.md`、`archives/` 或任意自由命名。
19. reader order 默认正文路径优先级：用户显式指定 > `drafts/vol-{N}-ch-{M}-two-agent.md` > `drafts/vol-{N}-ch-{M}-anti-ai.md` > `drafts/vol-{N}-ch-{M}-light.md` > `drafts/vol-{N}-ch-{M}.md` > `archives/vol-{N}-ch-{M}.md`
20. 归档 order 默认从 drafts 中选择候选，归档输出固定为 `archives/vol-{N}-ch-{M}.md`；若归档目标已存在，order 必须要求先备份再覆盖
21. novel-agent 不分析用户精修 diff，不写 memory；用户精修学习只由 updater 在归档时执行。归档正文是作者已接受文本，updater 应自动写入 `.claude/memory/polish-techniques.md`；只有无法判断采用基线时才询问作者确认基线，后续晋升到 `anti-ai.md` / `writer-style.md` 时才需要作者确认

## 检查完成的标准

- order 文件已不存在（被子 agent 清理）
- 对应产出文件存在且非空
- 如果超过 2 次重试仍失败，问作者是否手动介入

## 禁止事项

- ❌ 不用 Bash
- ❌ 不写 order 之外的文件
- ❌ 不直接写 settings/、chapters/、volumes/、prompts/、contents/、archives/、.claude/
- ❌ 不在一个循环里调多个子 agent
- ❌ 不做子 agent 该做的事（写了 order 调了人，等结果就行）

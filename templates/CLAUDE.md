# {project-name}

## AI 指引

本项目的写作流程由多个 agent 协作完成，定义在 `.claude/agents/` 下。

**开始写作：** 输入 `@novel-agent` 进入写作循环。

**写作流程：** 设定 -> 卷纲 -> 节点 -> 章纲 -> 内容填充 prompt -> 内容填充稿 + 事件建议 -> 润色 prompt -> 正文 -> 验收 -> 归档 -> 下一章

**临时文件规则：** `temp/` 用于存放废稿、实验稿和临时材料。除非用户明确点名要求读取某个 `temp/` 文件或目录，否则所有 agent 默认不得读取、搜索、引用 `temp/` 内容。

**项目结构：**
- `story.md` - 项目索引 + 主线拆纲
- `settings/world-setting.md` - 世界设定总索引
- `settings/world-setting/` - 按地域、势力、力量体系、历史、文化、物品资源等分类管理的世界设定
- `settings/character-setting/` - 主角、配角、临时角色和关系网络设定
- `settings/writing-style.md` - 文风与叙事偏好
- `settings/timeline.md` - 时间线
- `settings/numeric-ledger.md` - 关键数值台账
- `volumes/` - 卷纲
- `chapters/nodes/` - 独立剧情节点，可一节点拆多章，也可多节点合一章
- `chapters/` - 章纲
- `prompts/content/` - 内容填充提示词
- `prompts/polish/` - 润色提示词
- `contents/` - 内容填充稿，作为正文事实源
- `drafts/` - 正文草稿与润色稿候选；生成/重写正文的唯一默认输出目录
- `archives/` - 仅归档定稿；只有明确执行归档时才能写入
- `reviews/` - 验收报告、读者反馈、事件建议等评审文件
- `reviews/setup/` - 项目初始化与设定阶段评审
- `reviews/archive/` - 归档验证报告
- `reviews/audit/` - 全局审计与一致性检查报告
- `tools/` - 本地初始化、查询、校验和编排工具
- `.agent/` - 状态追踪 + agent 通信
- `.claude/memory/` - 写作动态记忆，各环节作者反馈持续积累
- `.claude/knowledge/` - 反 AI 规则、文风偏好、永久记忆、题材参考材料

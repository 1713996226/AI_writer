# AI-writer-helper 贡献说明

感谢你愿意改进 AI-writer-helper。本项目面向长篇连载小说生产，重点维护多 agent 工作流、设定检索、内容填充、正文候选、reader 评审和归档更新链路。

## 贡献方向

| 模块 | 路径 | 适合贡献的内容 |
| --- | --- | --- |
| Agent 定义 | `agents/` | 改进 agent 职责、输入边界、交接规则和输出约束 |
| Workflow SOP | `skills/` | 改进卷纲、节点、章纲、内容填充、润色、归档等流程 |
| 格式规范 | `knowledge/format-specs/` | 改进章纲、卷纲、记忆、终端输出和设定格式 |
| 场景技法 | `knowledge/scene-craft/` | 补充战斗、对话、环境、群像、转场等写作方法 |
| 题材画像 | `knowledge/genre-example/` | 新增题材档案、角色倾向、节奏模板和风格提示 |
| 反 AI 写作库 | `memory/anti-ai/` | 新增题材正反例、常见 AI 腔问题和改写规则 |
| 工具脚本 | `tools/` | 改进设定检索、设定审计、字数统计、归档格式化和外部调度 |
| 文档 | `README.md`、`docs/` | 改进使用说明、架构说明和实践案例 |

## 基本原则

- 改动必须有明确问题驱动，避免只因为“看起来更优雅”而重构。
- 新功能要向后兼容，不破坏已有小说项目的目录结构和归档文件。
- 涉及正文事实、设定事实或角色状态的流程，不得让 AI 擅自补全未知信息；未知内容写“待补充”。
- 修改 agent 或 workflow 时，同步更新相关文档，尤其是 `README.md`、`ARCHITECTURE.md` 或对应 SOP。
- 大型改动建议先开 Issue 说明问题、方案和兼容性影响。

## 本地检查建议

提交前建议至少执行：

```powershell
python tools/init.py --help
python tools/setting_lint.py --root <sample-novel-project> --format markdown
```

如果改动涉及外部调度，参考 `docs/orchestrator.md` 检查环境变量和命令示例是否仍然准确。

## 许可证与来源

AI-writer-helper 遵循 GPL-3.0。贡献即表示你同意你的贡献以 GPL-3.0 兼容方式发布。项目来源说明见 `NOTICE.md`。

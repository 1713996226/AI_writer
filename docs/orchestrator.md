# External Orchestrator

这个工具是在 Claude Code 外部运行的 agent 编排器。它不修改 Claude Code 本体，而是绕开当前 sub-agent 调度兼容问题，直接把项目文件、agent 定义和任务 order 发送给 Anthropic-compatible API。

## 能解决什么

- 避免 Claude Code sub-agent `0 tokens / 0 tool uses` 空跑。
- 避免 `thinking` / `reasoning_effort` 参数冲突；脚本不会发送这些字段。
- 保留多 agent 协作结构：每次运行仍指定 `volume-planner`、`chapter-planner`、`prompt-crafter`、`writer`、`reader`、`updater` 中的一个角色。
- 支持 dry-run，先看会读取哪些文件。

## 环境变量

PowerShell:

```powershell
$env:NOVEL_ORCH_API_KEY = "你的 API key"
$env:NOVEL_ORCH_BASE_URL = "https://api.deepseek.com/anthropic"
$env:NOVEL_ORCH_MODEL = "deepseek-chat"
```

也兼容：

```powershell
$env:DEEPSEEK_API_KEY = "你的 API key"
$env:ANTHROPIC_API_KEY = "你的 API key"
$env:ANTHROPIC_BASE_URL = "https://api.deepseek.com/anthropic"
$env:ANTHROPIC_MODEL = "deepseek-chat"
```

## Dry Run

```powershell
Set-Location C:\Users\17139\Documents\AIwriters\AI-writer-helper
python .\tools\orchestrator.py --project ..\my-novel --agent volume-planner --task "规划第一卷" --dry-run
```

## 保存模型响应

```powershell
python .\tools\orchestrator.py `
  --project ..\my-novel `
  --agent volume-planner `
  --task "根据 story.md 和 settings 规划第一卷" `
  --response-out reviews\volume-planner-response.md
```

## 按 JSON 写回项目

`--apply` 会要求模型返回 JSON，并由脚本写入项目文件。路径必须在小说项目目录内。

```powershell
python .\tools\orchestrator.py `
  --project ..\my-novel `
  --agent volume-planner `
  --task "生成 volumes/volume-1.md 的完整卷纲" `
  --apply `
  --response-out reviews\volume-planner-apply.json
```

期望 JSON：

```json
{
  "summary": "生成第一卷卷纲",
  "writes": [
    {
      "path": "volumes/volume-1.md",
      "mode": "overwrite",
      "content": "# 第一卷\n\n..."
    }
  ]
}
```

## 当前限制

- 这是顺序编排，不是真正并行。
- `--apply` 依赖模型返回合法 JSON；第一次建议先用 `--response-out` 人工检查。
- 真正并行的多 agent 需要下一步增加任务队列、文件锁、冲突合并和 reviewer gate。

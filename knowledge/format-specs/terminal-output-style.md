# Terminal Output Style

Claude Code terminal output can become unreadable when long streamed content is rendered in PowerShell or Windows terminals. Long tables or long reports may appear to repeat and overwrite later content. Treat the terminal as a status channel, not as the place for large reports.

## Hard Rules

- Do not print large tables in terminal replies.
- Do not print box-drawing tables in terminal replies.
- Do not print more than 20 lines of detailed report content in terminal replies.
- Do not repeat unchanged rows, file paths, checklist items, or update records in terminal replies.
- If a report is longer than 20 lines, write it to `reviews/` or the target artifact file and print only a short summary.
- If a generated artifact is longer than 80 lines, write it to file and report the path.
- Terminal summaries should use short bullets, not aligned tables.

## Summary Format

Use this format after long operations:

```markdown
完成：{任务名}

- 写入：{path}
- 修改：{path}
- 跳过：{reason}
- 冲突：{count} 个，详见 {review_path}
- 下一步：{next_action}
```

## Report Files

Use these destinations for detailed output:

- Setup and setting checks: `reviews/setup/setup-check.md`
- Volume planning reviews: `reviews/volume-{N}-review.md`
- Chapter outline reviews: `reviews/vol-{N}-ch-{M}-outline-review.md`
- Reader reports: `reviews/vol-{N}-ch-{M}-reader-review.md`
- Archive/update reports: `reviews/archive/vol-{N}-ch-{M}-archive-report.md`

## Duplicate Display Guard

Before printing a terminal summary, collapse duplicate lines. If the same file/action pair appears more than once, print it once with a count:

```text
- timeline.md: 新增“两年半后·引子事件”条目 x2
```

Prefer a single deduplicated line over repeated rows.

# setting-migration-sop

本 SOP 用于批量设定迁移、重归类和格式审计。它和普通 `setting-update` 不同：`setting-update` 处理单条设定变更，`setting-migration` 处理旧结构升级、已有设定移动/拆分/合并，以及角色/世界观设定文件的结构修复。

## 触发入口

迁移任务由 `.agent/task/setting-migration-order.md` 触发：

```yaml
type: setting-migration
mode: world-setting-split | setting-format-audit | setting-relocate | full-setting-upgrade
source:
  - settings/world-setting.md
  - settings/character-setting/
instructions: |
  用户对分类、移动、合并、拆分、角色文件中文化、角色分层或格式修正的要求
preserve_original: true
report: reviews/setup/setting-migration-report.md
```

updater 必须先读取 order，再按 `mode` 执行。迁移报告默认写入 `reviews/setup/setting-migration-report.md`，终端只输出短摘要。

## 通用原则

- 不擅自创造事实。缺失内容写“待补充”，并在报告中列出。
- 默认保留原始文件或原始内容的可追溯记录，除非用户明确要求删除。
- 迁移前先检查 `links` / `see_also` / 反向链接；移动或重命名后必须更新文件级链接，或在报告中列为待确认项。
- 角色与世界观都使用文件级 `aliases`、`links`、`see_also`；不手写 `backlinks`。
- 世界观目录名使用英文，世界观文件名使用中文。
- 角色目录名使用英文，角色文件名使用中文；旧 id/pinyin 写入 `aliases`。

## Character Tier Storage

角色设定按叙事重要性分层存储：

- 常驻/核心角色：`settings/character-setting/{中文角色名}.md`
- 背景板角色：`settings/character-setting/background/{中文角色名}.md`
- 群众角色：`settings/character-setting/crowd/群众角色.md`，每个群众角色使用 `## 角色名` 标题块

### 常驻/核心角色

常驻角色是一人一文件，保留完整结构：

- frontmatter 必须包含 `aliases`、`status`、`links`、`see_also`
- 必须包含 `# 角色名`
- 必须包含 `## 基础信息` 或 `## 基本信息`
- 必须包含 `## 认知 6 层模型` 或 `## 认知6层模型`
- 必须包含 `## 关系`
- 必须包含 `## 能力/技能边界`
- 必须包含 `## 状态历史`
- 必须包含 `## 情绪弧线`
- 必须包含 `## 来源记录`

### 背景板角色

背景板角色是常被提及、对组织关系/过往事件/世界真实感有作用，但极少直接出场或不需要完整内心驱动模型的角色。一人一文件，使用轻结构：

```markdown
---
aliases: []
status: draft | confirmed
role_tier: background
links: []
see_also: []
---

# 角色名

## 基础信息

## 叙事功能

## 关系

## 已知事实

## 出场/提及记录

## 来源记录
```

背景板角色不要求 6 层认知模型；缺失事实写“待补充”，不得编造。

### 群众角色

群众角色是极少出场、极少被提及、通常只承担一次性场景功能的角色。集中写入 `settings/character-setting/crowd/群众角色.md`：

```markdown
---
aliases: [群众角色, 路人, 临时角色]
status: draft
role_tier: crowd
links: []
see_also: []
---

# 群众角色

## 角色名

别名：...
- 功能：...
- 出现/提及：...
- 状态：一次性 | 可复用 | 待确认
- 来源：...
```

迁移时如无法判断角色层级，优先写入迁移报告等待作者确认；不要擅自把轻角色扩写成常驻角色。

## mode: world-setting-split

目标：将旧 `settings/world-setting.md` 中的大段世界观正文拆到 `settings/world-setting/{category}/{中文主题}.md`。

流程：

1. 读取旧 `settings/world-setting.md`。
2. 按语义识别地理、势力、能力体系、历史、文化、禁忌、物品资源、谜团、未确认内容。
3. 能确定主题和分类的内容，写入对应分类文件。
4. 分类不确定或未确认内容，写入 `settings/world-setting/pending/{中文主题}.md`。
5. 将 `settings/world-setting.md` 改为总索引，列出文件地图和迁移说明。
6. 每个新文件必须包含 frontmatter、主题标题、确认/待验证设定区和来源记录。
7. 迁移报告列出：新建文件、保留内容、待确认分类、未迁移内容。

推荐分类：

- `factions`
- `geography`
- `power-system`
- `history`
- `culture`
- `laws-and-taboos`
- `items-and-resources`
- `mysteries`
- `pending`

## mode: setting-format-audit

目标：检查 `settings/character-setting/**/*.md` 和 `settings/world-setting/**/*.md` 的格式是否符合规范，并修复异常文件。

流程：

1. 先运行 `python tools/setting_lint.py --root . --format markdown`。
2. 只读取 lint 报告中列出的异常文件。
3. 对可机械修复的问题直接修复：补 frontmatter、补必要标题、补空 `links` / `see_also`、补“来源记录”标题。
4. 对需要事实判断的问题写“待补充”，不得编造。
5. 修复完成后再次运行 lint，直到只剩用户确认项或无问题。
6. 报告列出修复项、未修复项、需要用户确认的文件。

世界观文件规范：

- 路径：`settings/world-setting/{english-category}/{中文主题}.md`
- frontmatter 必须包含 `aliases`、`status`、`source`、`links`、`see_also`
- 必须包含 `# 主题名`、`## 来源记录`
- 至少包含 `## 已确认设定` 或 `## 待验证设定`

## mode: setting-relocate

目标：按用户要求移动、拆分、合并、重命名已有设定文件。

流程：

1. 解析用户的 `instructions`，确认源文件、目标目录、文件名、移动方式。
2. 使用 `tools/setting_search.py --file <source> --backlinks` 或等价方式检查反向链接。
3. 移动/拆分/合并前，列出受影响的 `links` / `see_also`。
4. 执行移动后更新相关链接和 `settings/world-setting.md` 总索引。
5. 不确定的链接或冲突写入报告，等待用户确认。

角色重归类时：

- 从常驻角色降级为背景板角色：移动到 `background/`，改用轻结构，保留原有事实，不强行保留 6 层模型。
- 从背景板角色升级为常驻角色：移动到根目录，补完整结构，未知事实写“待补充”。
- 群众角色升级为背景板/常驻角色：从 `crowd/群众角色.md` 的标题块拆出为独立文件，并把旧标题/别名写入 `aliases`。
- 背景板角色降级为群众角色：合并进 `crowd/群众角色.md` 的 `## 角色名` 标题块，并更新链接。

## mode: full-setting-upgrade

按顺序执行：

1. `world-setting-split`
2. 角色文件中文化、角色分层与格式整理
3. `setting-format-audit`
4. 生成完整迁移报告

如果任何阶段出现大量不确定项，停止后续自动修复，只输出报告等待用户确认。

## 验收

- [ ] 旧 `settings/world-setting.md` 已成为总索引，或报告说明为什么未改。
- [ ] 世界观正文位于 `settings/world-setting/` 下的分类文件。
- [ ] 常驻角色位于 `settings/character-setting/{中文角色名}.md`。
- [ ] 背景板角色位于 `settings/character-setting/background/{中文角色名}.md`，且不要求 6 层模型。
- [ ] 群众角色位于 `settings/character-setting/crowd/群众角色.md` 的标题块。
- [ ] 角色和世界观文件都具备必要 frontmatter。
- [ ] 缺失事实均标注“待补充”，未被 AI 编造。
- [ ] 文件级 `links` / `see_also` 已更新，未手写 `backlinks`。
- [ ] 迁移报告已写入 `reviews/setup/setting-migration-report.md`。
- [ ] order 文件已清理。

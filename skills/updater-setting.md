# updater-setting-sop

规划、设定讨论、卷纲和章纲阶段产生的设定变更，只能由 updater 按本 SOP 落盘。updater 是档案管理员，不做创作性扩写，不擅自补全世界观百科或角色人生。

## 渐进式世界观原则

长篇、连载、系列文默认执行渐进式世界观：

- 只写当前阶段必须使用、作者确认或正文归档验证过的设定。
- AI 推测、规划阶段暂需、作者尚未确认的内容，只能进入待验证状态。
- 不为了填满模板而补完整地理、政治、历史、势力、神话或能力体系。
- `settings/world-setting.md` 是世界观总索引，不承载大段设定正文。

世界观设定正文写入 `settings/world-setting/` 下的动态分类文件。目录用英文，文件名用中文。

## setting-update-order 结构

非世界观设定仍可使用目标文件模式：

```yaml
type: character | timeline | genre | style | memory
action: create | modify | delete
target: settings/character-setting/{中文角色名}.md
content: |
  ...
reason: 作者/卷纲/章纲要求
```

世界观设定必须使用意图模式，不直接指定 `target: settings/world-setting.md`：

```yaml
type: world
action: upsert | delete
scope: confirmed | pending
topic: 青云宗
aliases: [青云门, 正道领袖]
category_hint: factions
content: |
  ...
source: vol-1-ch-3
reason: 本章需要明确青云宗内部派系关系
links:
  - settings/world-setting/geography/青云山.md
see_also:
  - settings/world-setting/power-system/灵根.md
```

## 世界观路由流程

处理 `type: world` 时必须按顺序执行：

1. 读取 `.agent/task/setting-update-order.md`，确认 `topic`、`scope`、`content`、`source` 存在。
2. 运行或等价执行 `tools/setting_search.py`，检索 `topic`、`aliases`、`category_hint`。
3. 读取命中的候选 Markdown 原文，判断是否同一设定对象。
4. 命中已有文件或标题块时，优先更新已有位置。
5. 未命中且 `category_hint` 明确时，新建 `settings/world-setting/{category_hint}/{topic}.md`。
6. 未命中且分类不明确时，新建 `settings/world-setting/pending/{topic}.md`。
7. 写入后检查 `links` / `see_also`，只维护文件间链，不手写 `backlinks`。
8. 新建分类或文件后，更新或提示更新 `settings/world-setting.md` 总索引。

不得绕过检索直接新建世界观文件。

## 世界观文件格式

```markdown
---
aliases: []
status: confirmed | pending
source: vol-{N}-ch-{M} | setup | volume-{N} | author
links: []
see_also: []
---

# {topic}

## 已确认设定

（仅写作者确认或正文归档验证过的内容。）

## 待验证设定

（写 AI 推测、规划暂需、尚未确认的内容。）

## 来源记录

- {source}: {reason}
```

## 角色设定分层

新增或调整角色时，updater 必须先判断角色层级。无法判断时写入报告或向作者确认，不要自动把轻角色扩写成常驻角色。

### 常驻/核心角色

适用：主角、核心配角、长期反复出场并有行为动机/关系变化/情绪弧线的角色。

路径：

```text
settings/character-setting/{中文角色名}.md
```

结构：

```markdown
---
aliases: []
status: draft | confirmed
links: []
see_also: []
---

# 角色名

## 基础信息

## 认知 6 层模型

## 关系

## 能力/技能边界

## 状态历史

## 情绪弧线

## 来源记录
```

### 背景板角色

适用：常被提及、对组织关系/过往事件/世界真实感有作用，但极少直接出场或不需要完整内心驱动模型的角色。

路径：

```text
settings/character-setting/background/{中文角色名}.md
```

结构：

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

背景板角色不要求 6 层认知模型。缺失事实写“待补充”。

### 群众角色

适用：极少出场、极少被提及、通常只承担一次性场景功能的角色。

路径：

```text
settings/character-setting/crowd/群众角色.md
```

结构：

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

群众角色不新建独立文件，除非后续升级为背景板角色或常驻角色。

## 角色写入流程

1. 检索角色名、别名、旧 id/pinyin，避免重复创建。
2. 判断层级：常驻/核心、背景板、群众。
3. 按层级选择目标路径和模板。
4. 写入 `aliases`、`status`、`links`、`see_also`；背景板/群众角色额外写入 `role_tier`。
5. 不确定事实写“待补充”，不擅自扩写。
6. 如角色升级/降级，改用 `setting-migration` 的 `setting-relocate` 规则移动或合并。

## 非世界观设定流程

### 时间线

1. 读取 `settings/timeline.md`。
2. 按时间顺序插入事件。
3. 涉及角色、势力或地点时标注关联。

### 记忆

只有作者明确要求“作为永久规则记住”“长期记住”“永久修改意见”时，才允许通过 setting-update 写入 `.claude/memory/` 或 `.claude/knowledge/`。普通改稿反馈不得自动转正。

## 删除设定

1. 确认删除范围。
2. 用 `tools/setting_search.py --file <target> --backlinks` 或等价方式检查反向链接。
3. 有依赖时，展示引用链给作者确认。
4. 无依赖或作者确认后，才可删除或标记废弃。

## 一致性检查

任何设定变更后检查：

- [ ] 世界观设定已经先检索再落盘。
- [ ] 新世界观文件位于 `settings/world-setting/` 下的合适分类目录。
- [ ] 角色文件位于正确层级目录。
- [ ] 未确认内容没有写入 `## 已确认设定`。
- [ ] 新内容不与现有 `settings/` 下文件矛盾。
- [ ] 文件间只维护 `links` / `see_also`，未手写 `backlinks`。
- [ ] 新文件 frontmatter 格式正确。
- [ ] 来源记录包含 `source` 和 `reason`。
- [ ] order 文件已清理。

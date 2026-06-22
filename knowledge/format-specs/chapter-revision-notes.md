# Chapter Revision Notes

`chapter-revision-notes` is temporary memory for all revision feedback on one chapter across outline, prompt, content fill, prose, optional light polish, and review. It prevents the model from forgetting earlier decisions while the chapter is still before archive.

## Path

Use one file per chapter:

```text
.agent/revision-notes/vol-{N}-ch-{M}.md
```

This file is temporary. It is active until the chapter is archived.

## When To Create Or Update

Create or update the file whenever any same-chapter revision feedback appears:

- chapter-planner receives outline feedback from the author.
- prompt-crafter receives prompt constraint, keep, or avoid feedback from the author.
- content-fill workflow receives event structure or content-fill feedback from the author.
- writer receives prose feedback from the author.
- style-polisher receives light-polish feedback from the author.
- reader finds issues that require revision.
- the author says "改", "不要这样", "保留这个", "这条别再犯".
- the author corrects chapter outline, prompt, content fill, or prose for the same chapter.
- a rewrite fixes part of the prose but leaves other issues open.
- the same chapter enters review more than once.

Do not create this file for one-shot accepted chapters with no revision feedback.

There is no separate "revision mode". All same-chapter revision feedback is first written here, then the normal outline/prompt/content-fill/prose/light-polish step reads this file and updates its artifact.

## Required Format

```markdown
# Revision Notes: vol-{N}-ch-{M}

## Scope

- chapter: vol-{N}-ch-{M}
- outline: chapters/vol-{N}-ch-{M}.md
- content_prompt: prompts/vol-{N}-ch-{M}-content-prompt.md
- content: contents/vol-{N}-ch-{M}-content.md
- polish_prompt: prompts/vol-{N}-ch-{M}-polish-prompt.md
- prose_draft: drafts/vol-{N}-ch-{M}.md
- light_polish: drafts/vol-{N}-ch-{M}-light.md
- anti_ai_polish: drafts/vol-{N}-ch-{M}-anti-ai.md
- two_agent_polish: drafts/vol-{N}-ch-{M}-two-agent.md
- archived: archives/vol-{N}-ch-{M}.md
- status: active

## Active Revision Constraints

- [open] R001: {must-fix instruction}
  - stage: outline/prompt/content-fill/prose/light-polish/review
  - source: planner/user/reader/self-check
  - evidence: {short quote or issue summary}
  - target: {outline/prompt/content-fill/scene/paragraph/whole chapter}
  - priority: high/medium/low

## Accepted Fixes To Preserve

- [keep] K001: {accepted change that must not be reverted}
  - stage: outline/prompt/content-fill/prose/light-polish
  - applies_to: {outline field/prompt/content event/scene/paragraph/character/style}

## Rejected Directions

- [avoid] A001: {direction or wording that must not reappear}
  - stage: outline/prompt/content-fill/prose/light-polish
  - reason: {why}

## Revision Log

- YYYY-MM-DD HH:mm: {what changed, which items closed/opened}
```

## Rules

- Before writing or rewriting the chapter outline, prompt, content-fill manuscript, prose, or light-polished prose, read this file if it exists.
- Every open item must be checked after the relevant artifact is updated.
- Do not remove closed/keep/avoid entries before cleanup.
- When a fix is completed, change `[open]` to `[closed]` and add one log line.
- If a later author instruction conflicts with an earlier note, keep both and mark the older one `[superseded]` with a short reason.
- Keep entries concrete. Bad: "文风更好". Good: "删掉第二场里三处总结性心理解释，改成动作和对话推动".
- One chapter has one shared notes file. Do not create separate outline/prompt/prose notes for the same chapter.

## Permanent Revision Opinion Entry Points

Temporary revision notes must not be promoted automatically during ordinary writing or review. Permanent revision opinions can be added only through these three routes:

1. initialization creates permanent revision opinions confirmed for the project.
2. the author directly orders a permanent revision opinion to be added.
3. during cleanup of chapter revision notes, updater asks which temporary notes should become permanent.

## Archive Behavior

When the chapter is archived:

1. updater reads this file.
2. updater summarizes all temporary notes.
3. updater asks the author which notes, if any, should become permanent revision opinions.
4. only author-selected notes are written to `.claude/memory/writing-memory.md`, `.claude/knowledge/anti-ai.md`, or `.claude/knowledge/permanent-memory.md`.
5. chapter-only notes are summarized in `reviews/archive/vol-{N}-ch-{M}-archive-report.md`.
6. the notes file is deleted or moved to `reviews/vol-{N}-ch-{M}-revision-notes.md` if the author wants an audit trail.

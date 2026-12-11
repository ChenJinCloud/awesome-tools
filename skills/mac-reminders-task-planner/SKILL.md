---
name: mac-reminders-task-planner
description: Parse a user's natural-language work request into a bounded, actionable task plan and write the confirmed tasks to Apple Reminders on macOS. Use when the user asks to break down work, create a todo, add tasks, update a task list, or record an action in Mac Reminders.
---

# Mac Reminders Task Planner

Turn a natural-language request into a small, bounded set of Apple Reminders tasks. Keep the plan focused on the stated outcome; do not expand it into unrelated projects, research, automation, or long-term planning.

## Core rule

拆解，但不发散：只保留完成用户明确目标所必需的步骤。

## Workflow

1. Identify the requested outcome, deadline, context, and any named person, project, or list.
2. Break it into the smallest useful set of concrete actions. Prefer 3–7 tasks; use fewer for simple work and more only when the request truly requires it.
3. Remove speculative, optional, or unrelated tasks. Do not invent deadlines, owners, priorities, dependencies, or tool choices.
4. For each task, produce a concise verb-led title. Put necessary context in the note, not in an overlong title.
5. If a missing detail would materially change the task, ask one focused question. Otherwise use a clearly stated low-risk default.
6. Before writing, show a compact preview containing the target Reminders list and each task title, due date, priority, and note. Ask for confirmation unless the user explicitly requested immediate writing of the exact task(s).
7. Write to Apple Reminders using macOS automation (`osascript`/AppleScript) or an equivalent local Reminders integration. Do not use browser automation for local Reminders.
8. Verify that each created reminder exists in the intended list and report the exact titles and any fields that were not set.

## Defaults

- Default list: the user's default Reminders list, or `Reminders` if it is clearly available.
- Default due date: none. Never infer “today” or “tomorrow” unless the user says so.
- Default priority: none.
- Default notes: none unless context is needed to make the task actionable.
- If the user names a list, use that list; if it does not exist, stop and ask whether to create it or use another list.

## Scope guardrails

- Do not create recurring reminders unless recurrence is explicitly requested.
- Do not create subtasks, tags, locations, alarms, or attachments unless requested or necessary for the stated outcome.
- Do not create duplicate reminders when an existing matching reminder can be found; report the match and ask whether to update it.
- Do not write credentials, secrets, private tokens, or sensitive content into reminder titles or notes.
- A write to Reminders is an external state change. Confirm immediately before writing when the user's request was only to plan or break down work.
- If macOS asks for permission to control Reminders, explain the prompt and let the user approve it; never bypass the permission prompt.

## Output format before writing

Use this compact preview:

```text
清单：<list>

1. <task title>
   截止：<date or none>｜优先级：<priority or none>
   备注：<note or none>
```

After writing, report:

- list used;
- reminders created or updated;
- due dates/priorities actually set;
- any blocked or skipped item and why.

## Examples of bounded decomposition

User: “把移动硬盘写入权限问题处理好。”

Good tasks:

1. 确认移动硬盘文件系统和当前挂载状态
2. 安装并授权 NTFS 写入驱动
3. 重新挂载移动硬盘
4. 验证实际写入权限

Do not add unrelated tasks such as reorganizing all files, reformatting the disk, or designing a backup strategy unless requested.

User: “下周准备即刻经验贴。”

Good tasks:

1. 确认经验贴主题和结论
2. 整理可复现步骤
3. 校对并发布

Do not automatically add audience research, content calendar planning, or promotion tasks.

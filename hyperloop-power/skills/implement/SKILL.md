---
name: implement
description: Plan and build a story in vertical slices. Use in the Specify stage before writing spec.md or plan.json (planning part), and when opening a service session to build from an approved DevSpec and TestSpec (build part).
---

# Implement

Two jobs that happen in different sessions. Read only the reference for the job at hand; the other one is not needed in this session.

| You are | Read | You produce |
| --- | --- | --- |
| In the story chat, about to write `spec.md` or `plan.json` | `references/planning.md` | `spec.md`, `spec/{k}-{service}.md`, `plan.json` |
| In a service chat, about to build from an approved spec | `references/building.md` | code and tests, slice by slice, `slice-log.md` |

What this skill owns: what a slice is, the plan a clean session can execute, slice bookkeeping and commits, and what to do when the plan does not fit reality.

What it does not own: the red-green cycle (skill `tdd`), failure classification (skill `diagnose-failure`), and the stage gates (steering).

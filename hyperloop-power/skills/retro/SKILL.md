---
name: retro
description: Look back over a finished HyperLoop story and record where the agent stumbled and what in its environment would have prevented it - a missing check, an unclear rule, a missing pointer, a wasteful step. Use when closing a story, after a story needed more than one gate run or raised its tier, or when a person asks why a run went badly.
---

# Story retrospective

The aim is to improve the next run by changing the environment: the pack, the scripts, the repo's checks, the knowledge base. It is not a performance review of this run and not a place for resolutions to "be more careful".

## Read the record, not your memory

- `.track/` markers with their times: how long each stage took, which stage was re-entered.
- `story-verdict.json`, `story.json`: gate runs, `failure_class` of each failure.
- `review.json`: must-fix findings and their rule ids.
- `slice-log.md`, the evidence log: cases that needed several attempts, notes on suspected wrong cases, duplicates noted between skill layers.
- `decision-summary.md`: questions asked late that could have been asked in Align.
- The load log: skills expected by `plan.json` against skills loaded.

## Look for these

| Kind | Sign in the record | Usual remedy |
| --- | --- | --- |
| **Navigation** | Long search for a file, a rule or a command | A pointer in the repo's knowledge base or the graph; not a longer steering file |
| **Missing check** | A defect a script could have caught reached review or a person | A deterministic check: linter rule, post-check rule, gate layer |
| **Rule not followed** | Must-fix with a rule id the agent had loaded | Reword the rule, or move it to a script if it is mechanical |
| **Rule not loaded** | Must-fix with a rule id from a skill missing in the load log | Fix skill selection or the trigger words |
| **Dead instruction** | A paragraph in steering or a skill that changed nothing in this or earlier runs | Remove it |
| **Duplicate** | Same rule met in two layers during Build | Fix per `PLATFORM-CONTRACT.md` |
| **Late question** | A decision asked in Build or Verify | A prompt in Align for that kind of gap |
| **Weak case** | A case killed no mutant, or a defect slipped past green tests | A missing case type in the TestSpec guidance |
| **Wrong tier** | Tier raised mid-story | The triage criteria |
| **Waste** | A large read or tool call that produced little | Delegate it, or give the agent a narrower tool |

Mechanical problems get mechanical remedies. If a rule can be checked by a script, propose the script and propose removing the prose; an instruction the agent must remember every time is the weakest remedy.

## Write `retro.md`

At most one page, copied out of `$STORY` before the story area is deleted.

```markdown
# Retro {story}: tier {T?}, {n} gate runs, {n} review rounds, degraded {yes/no}

| # | What happened (with the file that shows it) | Kind | Proposed change | Where |
| --- | --- | --- | --- | --- |
| 1 | TC-04 needed 3 attempts; slice-log shows the fee rounding rule was not in the TestSpec | Weak case | Add "rounding" to the case types | generate-devspec |
```

Order by cost to the run. Each row cites the record. If nothing went wrong, write one line saying so; do not invent findings.

## Limits

- One story is one data point. Mark a proposal "seen once"; a change to the pack waits until it is seen again or confirmed by the eval set.
- Propose; do not edit the pack, the scripts or the standards from inside a story.
- A change to a skill or steering file is measured before and after on the golden tasks, not adopted on the strength of one retro.

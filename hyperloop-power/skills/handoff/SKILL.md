---
name: handoff
description: Write the short note a fresh chat needs to continue a story - at the end of the story chat before service chats start, at the end of a service chat before the story-verify chat, or when a chat has grown long and must be restarted. Use whenever work on a HyperLoop story moves from one chat to another.
---

# Handoff between chats

The next chat starts with nothing. Everything durable is already in `$STORY` and in commits; what is missing is the map: which files matter, what state the work is in, and what was learned that no artifact records.

A handoff note is that map. It is short because it points; it does not retell.

## Write `$STORY/handoff/{from}-to-{to}.md`

```markdown
# Handoff: {from chat} -> {to chat}

## Start here
Steering to read, in order. Skills to load. The one command that shows current state.

## State
Phase and stage reached. Markers present in .track/. Branch and last commit per repo.
Slices done / remaining (service chats). Gate verdict if one has run.

## Read these
- path: why it matters for the next chat
(artifacts only: DevSpec, TestSpec, plan.json entry, spec/{k}-{service}.md, platform-brief.md, notes/*.md)

## Not written down anywhere else
Things learned in this chat that the next one would otherwise rediscover:
a non-obvious dependency, an environment quirk, a test that is slow or flaky and how to run it,
a decision the person made in conversation that is not yet in decision-summary.md (add it there too).

## Open
Suspected wrong cases, questions waiting for a person, anything deferred to review.
Degraded: yes/no, and why.
```

## Rules

- **Point to artifacts; never copy from them.** If it is in the DevSpec, the TestSpec, `plan.json`, a commit or a diff, give the path. Copied content drifts from its source and the next chat cannot tell which is right.
- **Only facts and state.** No account of how the work went. No reasoning the artifacts already hold.
- **A decision made in chat goes into `decision-summary.md` first**, then the note points to it. The note is not a second place for decisions.
- **Name the skills to load**, so the next chat does not have to infer them.
- **No secrets, tokens or customer data.**
- If the "Not written down anywhere else" section is empty, say so. That is the normal case when the artifacts are good.

## Per transition

| From | To | What the note must settle |
| --- | --- | --- |
| Story chat | Service chat, one note per service | Order of services, this service's slices and cases, the seam, the test command |
| Service chat | Story-verify chat | Per service: slices done, post-check result, contract-test result, suspected wrong cases |
| Any chat that grew long | Same role, new chat | Exact point reached inside the stage, the next action |

## Receiving

The receiving chat reads the note first, then the files it lists, then checks the stated state against reality (branch, last commit, markers). If they disagree, the artifacts and the repo are right and the note is wrong; say so before continuing.

---
name: delegate
description: Hand a bounded task to a sub-agent with a fresh context - exploring the codebase for facts, generating contract or flow tests from a specification, or any other reading-heavy or independence-critical job. Use before dispatching any sub-agent in a HyperLoop story, and when a question needs wide reading that would crowd the current chat.
---

# Delegate to a sub-agent

Two reasons to delegate, and they lead to different briefs:

- **To protect this chat's context.** Wide reading (who calls this, where is this rule implemented, what does the downstream service return) produces a lot of text and a short answer. Send a sub-agent to read; keep only the answer.
- **To get an independent result.** A test written by someone who has seen the implementation tends to agree with it. A reviewer who watched the code being written sees what was meant. For these the sub-agent must not receive your reasoning or your code.

A sub-agent knows nothing you do not put in its brief or point it to.

## Writing the brief

1. **One task, one result.** State the question or the artifact to produce in one sentence. If you need two results, send two sub-agents.
2. **Point, do not paste.** Give paths to the spec, the interface definition, the repo and the files to start from. Pasted excerpts go stale, cost context twice, and carry your selection bias.
3. **Say what to leave alone.** Files it must not edit, directories it must not read. For an independent result, name what is withheld and why ("do not read `src/main`; the tests must come from the specification").
4. **Define done.** What the result must contain and how you will check it.
5. **Fix the return format.** Where to write the full result (a file in `$STORY`) and what to send back (a few lines). Ask it to list what it could not determine instead of guessing.
6. **Leave out your conclusions.** Do not tell an explorer what you expect it to find, or a reviewer that the code is correct.

Use the reference that matches the job:

| Job | Reference |
| --- | --- |
| Find facts in code, graph or docs | `references/explorer-brief.md` |
| Write contract or flow tests from the specification | `references/test-gen-brief.md` |
| Review a diff | skill `code-review` owns that brief |

## Running several at once

Independent questions can go to separate sub-agents in parallel. They are independent when no one's answer changes another's question and none writes to a file another reads or writes. Two sub-agents never edit the same file.

Do not wait idle on an explorer: carry on with work that does not depend on its answer.

## When the result comes back

A sub-agent's report is a claim. Before using it:

- **Explorer**: open two or three of the cited paths and check they say what the notes say. A fact without a path is not a fact yet.
- **Test generator**: the tests exist on disk, carry their case ids, and run. Read which cases it says it could not cover.
- **Any**: check the diff shows only the files it was allowed to touch (skill `verify-before-claim`).

If the result misses the point, the brief was unclear. Fix the brief and dispatch again with a fresh sub-agent; do not patch the result yourself and do not argue with the old one.

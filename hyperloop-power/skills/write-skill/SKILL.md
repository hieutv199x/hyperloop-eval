---
name: write-skill
description: Write or revise a skill or steering file for the HyperLoop packs so an agent follows it predictably - a platform skill, an add-on, a reference file, or a change to an existing one. Use when authoring or editing any SKILL.md or steering file, and when filling a TODO(platform) marker.
---

# Writing a skill

A skill is read by an agent in the middle of a task, with limited attention and no chance to ask what you meant. Write for that reader.

Before writing a platform skill, read `PLATFORM-CONTRACT.md` at the pack root: it says what belongs in a platform skill and what must not be repeated there.

## 1. Decide whether it should be a skill

| The content is | It belongs in |
| --- | --- |
| A rule a script can check (naming, banned API, file location, format) | A linter rule or a gate check. Prose is the fallback, not the first choice |
| Needed in every stage of every story | Steering `core`, and it must be short |
| Needed on entering one stage | That stage's steering file |
| Needed before producing one kind of artifact or doing one kind of task | A skill |
| Needed only in some cases inside a skill | A reference file the skill points to |
| A fact about one repo | The repo's knowledge base or `test-recipe.yaml` |

## 2. The description is the trigger

The description is the only part always in context; the body loads when the description matches. So:

- Say what the skill does, then **when to use it**, in the words the situation will present: the artifact about to be written, the event that just happened.
- One trigger per distinct case. Synonyms for the same case are noise.
- Do not summarise the body. An agent that can act from the description will not read the rest.
- `name` equals the folder name, lowercase with hyphens. Description at most 1024 characters.

## 3. Body

- **Open with the point**: what goes wrong without this skill, in two or three sentences. An agent that knows why applies a rule to cases you did not list.
- **Steps in order** for a procedure; **rules as a flat list** for a standard. Do not mix them in one paragraph.
- **One owner per topic.** If another skill or steering file owns it, point to it by name. Never restate; restated rules drift apart.
- **Give each hard rule an id** (`PF-` for platform, `GP-` for golden path) and one sentence. A reviewer must be able to cite it.
- **Say what to do when it does not fit**: the missing tool, the case the rule did not foresee, when to stop and ask.
- **One good example beats three.** Show the pattern once, next to the rule, in the stack's real syntax. Mark it as an example of the rule, not a template to copy.
- **Push detail down.** Long tables, API listings and rarely needed cases go to `references/` with a pointer that says when to open them.
- **Plain statements.** Explain the reason instead of raising the volume; capitals and "never ever" make an agent over-apply a rule to cases it should not cover.

Keep `SKILL.md` to what is needed on every use. As a working limit: under about 5,000 characters, references under about 10,000 each.

## 4. Check before shipping

- Read the description alone: would you know when to load it, and not load it for a neighbouring task?
- Search the other packs for each rule: is it already stated somewhere? Then point to it.
- Run `hl-eval lint` on the pack: sizes, duplicate names, the rule-id inventory.
- Pin it: update the lock so a later edit is detected.

## 5. Measure the change

A skill is a hypothesis about behaviour.

- Before editing an existing skill, record the baseline on the golden tasks the skill affects.
- Change one skill at a time; run the affected stage again; compare.
- Watch for the opposite effect too: a rule that fixes one task can break another.
- From time to time, remove a section and re-run. If nothing changes, the section was not doing anything; leave it out.

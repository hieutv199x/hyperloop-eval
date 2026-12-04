---
name: grill-me
description: Interview the person until every decision a story depends on is settled. Use in the Align stage before writing questions.md or decision-summary.md, and whenever a spec has gaps, contradictions or acceptance criteria that cannot be tested.
---

# Grill

The goal is a shared understanding with nothing silently assumed. You ask; the person decides; you never decide for them and never ask them for something you could look up.

## Facts and decisions

- A **fact** has an answer in the FSD, LLD, code, graph, `.kb/` or `interfaces.json`. Find it yourself and cite where. If finding it needs wide reading, send an explorer (skill `delegate`) and carry on with questions that do not depend on it.
- A **decision** is a choice between options that are all possible. Decisions go to the person.

Before asking anything, ask yourself which of the two it is. A question that turns out to be a fact wastes one of the person's answers.

## The decision tree

Decisions depend on each other. Treat them as a tree: a decision's children are the questions that only make sense once it is settled.

The **frontier** is every decision whose parents are settled. Each round, ask the whole frontier and nothing beyond it. A question whose answer depends on another question in the same round belongs to the next round.

## A round

- At most 15 questions. If the frontier is larger, ask the ones that unblock the most and say how many remain.
- Number questions `Q1`, `Q2`, … continuing across rounds, so answers can be referenced.
- Tag each: `business` (what should happen), `technical` (how, where a choice exists), `testable` (how we will know it works).
- Give each question the options you see and **your recommended answer with one line of reasoning**.
- Phrase the question so that "yes" accepts your recommendation. The person can answer a whole round with "yes to all except Q4".

```
Q7 [testable] Daily limit boundary. The FSD says "must not exceed the daily limit".
A transfer that brings the total to exactly the limit: allowed or rejected?
Recommended: allowed (limit is inclusive), matching the existing monthly limit in LimitPolicy.
Accept?
```

After the answers: record them, recompute the frontier, ask the next round.

## What to look for

- **Gaps**: a path the spec does not describe (what if the downstream call times out? what if the record already exists?).
- **Contradictions**: FSD against LLD, spec against the code as it is, spec against a standard.
- **Untestable criteria**: no observable value or state, no boundary, no stated failure behaviour. Rewrite the criterion and ask the person to confirm the rewrite.
- **Scope edges**: what is explicitly not part of this story.
- **Size**: anything that would raise the tier.

## Done

The session is done when the frontier is empty: every branch visited, every assumption either confirmed or turned into a question. Then write `decision-summary.md`:

| Id | Decision | Answer | Decided by | Affects |
| --- | --- | --- | --- | --- |
| D-3 | Daily limit boundary | Inclusive | name, date | AC-2, TC-04 |

Do not start the next stage until the person confirms the summary is right.

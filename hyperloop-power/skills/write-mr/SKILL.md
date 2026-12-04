---
name: write-mr
description: Write the merge request description for a finished HyperLoop story so the approver can judge it without reading the whole diff - what changed, the evidence it works, and how risky the merge is. Use in the Handoff stage before Stop 3, on both the full and the lite route.
---

# Merge request description

The reader is the person at Stop 3, who did not run the session. They decide to approve from this text and the gate's verdict. Give them the smallest thing that lets them decide, and nothing they have to take on trust.

Write it only after the last gate run; every number in it comes from that run (skill `verify-before-claim`).

## Template

```markdown
## {story key}: {what is true after this merge, in one line}

### What changed
{The smallest view that makes the change clear: a call tree, a before/after of the interface,
a short pseudocode of the new rule, or a file tree for a structural change. Not a file-by-file list.}

Scope: {n} files, all on the DevSpec change list. {Or: list any that are not, with the approval.}

### Evidence
| Case | What it proves | Result |
| --- | --- | --- |
| TC-01 | ... | green |
Gate: {verdict}, run {time}, commit {sha}. Mutation on changed lines: {score}; weak cases: {ids or none}.
Review: must-fix {0}, should-fix {n} ({one line each, or "none"}).
Waivers: {case id, reason, who signed} or none.

### Merge risk
Reversible: {yes: revert is enough | no: why (migration, published contract, message format)}
Blast radius: {who is affected if this is wrong: one endpoint, all callers of X, a batch job}
Rollout notes: {order across repos, feature flag, migration step} or none.

### Not in this MR
{Deferred items and follow-ups, each with where it is tracked.}

Spec: {path to DEVSPEC and TESTSPEC, or mini-spec}
```

## Guidance

- **Lead with the outcome**, in the domain's words, not with the mechanics.
- **Show, briefly.** One small diagram or diff-style sketch beats three paragraphs. Keep only the calls, fields or states needed to see the change.
- **Evidence is execution, not description.** Case ids with results from the gate. For a defect fix: the test that failed before and passes now.
- **Be exact about risk.** A change that a revert undoes is low risk even when large. A schema migration, a published contract change or a new message format is not undone by a revert; say so plainly, and say what would be.
- **State what was not done.** A reviewer who finds an unmentioned gap stops trusting the rest.
- **No adjectives about quality.** The table speaks.

## Several repos

One MR per repo. Each description carries the same story line and a "Related MRs" list from `changeset.json`, plus the merge order (providers before consumers).

<!-- TODO(platform): MR template fields the platform requires (labels, target branch rules, linked ticket format) and the mr-record integration. -->

---
name: code-review
description: Review a story's diff with a fresh-context reviewer along three separate axes - spec, standards, and tests - and return must-fix findings with rule ids. Use in the Verify stage after the hard gate passes, on the lite route before commit, and before handoff.
---

# Code review

The session that wrote the code is the wrong one to review it: it knows what it meant. Review is done by a sub-agent that starts empty and reads only what you hand it.

## 1. Pin what is being reviewed

- Diff: `git diff {base_sha}..HEAD` for each repo, with `base_sha` from the DevSpec's Git base table. Confirm the ref resolves and the diff is not empty before dispatching.
- Commits: `git log {base_sha}..HEAD --oneline`.
- Split the diff into production files and test files; the reviewer gets both, labelled.

## 2. Collect the reviewer's reading list

- **Spec**: `DEVSPEC-*.md`, `TESTSPEC-*.md` (or `mini-spec.md`), `decision-summary.md`.
- **Evidence**: `story-verdict.json`, `report.md`, the red-green evidence log.
- **Standards**: the repo's documented conventions, `interfaces.json`.

<!-- TODO(platform): standards sources for the Standards axis - platform-index (golden path, rule ids GP-xxx), the platform skill's rules (PF-xxx), stack and security standards. Without them the Standards axis can only check the repo's own documented conventions; say so in the report and set degraded. -->

## 3. Dispatch

Use `references/reviewer-brief.md` as the sub-agent's prompt, filling in paths. Give paths, not pasted content, and do not add your own summary of what the code does: the reviewer should form its view from the diff.

One sub-agent per axis when the diff is large; one for all three when it is small. Either way the axes are reported separately.

## 4. The three axes

**Spec.** Does the diff do what was approved, all of it and no more?
- required behaviour that is missing or partial
- behaviour nobody asked for
- behaviour that looks implemented but is wrong against an AC or decision
- files changed that are not on the change list (HL-CORE-04)

**Standards.** Does the code follow the rules that apply to it?
- every breach cites the rule id and the line
- beyond documented rules, the reviewer may flag design smells (unclear names, duplicated logic, speculative abstraction, logic living far from its data); these are judgement calls and never must-fix on their own
- comments added by this diff (HL-CORE-10), and comments in touched lines that the change has made false
- skip anything a linter or formatter already enforces

**Tests.** Do the tests prove what the TestSpec says, and were they weakened?
- a case id with no test, or a test that does not assert the case's expected literal
- tests removed, skipped or disabled in this diff
- assertions loosened in this diff
- expected values recomputed from the implementation
- doubles standing in for the service's own classes
- cases the gate marked weak (no mutant killed)
- any edit to the TestSpec after its lock (HL-CORE-06)

A change can pass one axis and fail another, which is why they are not merged into one ranked list.

## 5. Output

Write `review.json` to `$STORY`:

```json
{
  "files_reviewed": ["..."],
  "must_fix": [
    {"axis": "tests", "rule": "HL-CORE-06", "file": "src/test/.../TransferTest.java", "line": 88, "finding": "TC-03 assertion changed from code LIMIT_EXCEEDED to any 4xx"}
  ],
  "should_fix": [],
  "degraded": false
}
```

- `must_fix`: a breach of an approved spec item, of a rule with an id, or of test integrity. Each entry has an axis, a rule id, a location and one sentence. No rule id, no must-fix.
- `should_fix`: judgement calls. They do not block.

End with one line per axis: number of findings and the most serious one. Any `must_fix` sends the story back to phase 3.

## What the reviewer does not do

- Fix the code.
- Re-run the hard gate; it reads the gate's output.
- Praise. The report lists findings and what was checked without finding anything.

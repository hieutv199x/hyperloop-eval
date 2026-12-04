---
name: receive-review
description: Act on review findings by checking each one against the code before changing anything. Use when a reviewer sub-agent, the hard gate or a person returns findings on a story's change, before implementing any of them.
---

# Receiving a review

A finding is a claim about the code. Check the claim, then act. Agreeing quickly and changing code you have not re-read produces a second defect.

## For each finding

1. **Restate it** in your own words: what it says is wrong, and where.
2. **Check it** against the code and the spec. Open the file and line. Reproduce it if it is behavioural: write or run the test that would show it.
3. **Decide**:
   - *Correct*: fix it. If it is a behaviour defect, it goes through a red-green cycle (skill `tdd`): a test that fails because of the defect, then the fix.
   - *Correct but out of scope*: it needs a file off the change list or contradicts an approved decision. Do not fix it here; report it for the person (HL-CORE-04).
   - *Wrong*: the reviewer lacked context or misread. Answer with the evidence: the spec line, the test, the output. Do not change the code to make the finding go away.
   - *Unclear*: ask what is meant before touching anything. If several findings are related and one is unclear, resolve the unclear one first; partial understanding leads to a partial fix.

## Order

Must-fix before should-fix. Within must-fix: test-integrity findings first, because the other fixes rely on the tests being trustworthy; then spec; then standards.

One finding, one change, one run of the tests. Do not batch unrelated fixes into one edit.

## What a fix may not do

- Weaken or remove a test to satisfy a finding (HL-CORE-06).
- Add capability "while here" that the spec does not ask for. A suggestion to make something more general, configurable or defensive is checked against the spec first: if nothing in the DevSpec needs it, decline it and say why.
- Touch files outside the change list.

## Reporting back

For each finding, one line: fixed (with the test and commit), declined (with the evidence), or escalated (with the question). No thanks, no apology, no "good catch": the fix or the evidence is the response.

If you declined a finding and later discover it was right, say so plainly and fix it.

After the fixes, the hard gate runs again from its first layer. Findings are closed by the gate and the re-review, not by your statement that they are resolved (skill `verify-before-claim`).

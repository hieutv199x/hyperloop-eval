---
name: diagnose-failure
description: Find the cause of a failing test, gate or build before changing anything, then classify it as a product defect, a test or environment defect, or a wrong acceptance criterion. Use when the hard gate fails, when a test fails unexpectedly during Build, or after two attempts at a fix have not worked.
---

# Diagnose, classify, then fix

A fix made without knowing the cause either misses or moves the problem. In HyperLoop there is a second reason to slow down: where a failure is fixed depends on what kind it is, and fixing it in the wrong place (editing the test when the code is wrong, or the code when the criterion is wrong) defeats the gate.

## 1. Read before touching

- Read the whole failure: message, stack, the assertion's expected and actual values, the layer of the gate that failed.
- Reproduce it with one command. Note whether it fails every time. A failure you cannot reproduce is investigated as an environment or ordering problem, not patched.
- Look at what changed: the diff since the last green run of that test.

## 2. Trace to the cause

- Follow the wrong value backwards from where it was observed to where it was produced. Fix at the origin, not where the symptom shows.
- When the path crosses components (service to service, service to database, handler to queue), find which boundary first carries the wrong data: log or assert at each boundary once, then narrow.
- Compare with something similar in the repo that works. List every difference; do not dismiss any as irrelevant until checked.

## 3. One hypothesis at a time

State it: "X is the cause because Y". Make the smallest change that tests it. If it is wrong, undo the change before trying the next idea; do not stack attempts.

After three failed hypotheses, stop. Either the problem is not where you are looking, or the design does not fit the requirement. Report what you tried and what each attempt showed, and ask.

## 4. Classify

| The failing check says | And you found | Class | Route |
| --- | --- | --- | --- |
| Expected value from the TestSpec is not produced | The code does something else | **Product defect** | Phase 3, the slice that owns the case. Reproduce with a failing test, then fix (skill `tdd`). |
| Expected value from the TestSpec is not produced | The test sets up or asserts the case wrongly, or the environment is broken | **Test or environment defect** | The test's author: the service chat for unit tests, the test generator for contract and flow tests. The test is corrected to match the TestSpec, never to match the code. |
| The code does what the FSD and decisions say | The case's expected value or the AC itself is wrong or missing | **Wrong criterion** | Phase 1. A person decides; the TestSpec is unlocked and re-approved. |
| Mutation: a case kills no mutant | The test asserts too little | **Test defect (weak)** | The test's author strengthens the assertion to the TestSpec's literal. |
| Contract diff reports a breaking change | The DevSpec did not approve it | **Product defect** | Phase 3. If the break is intended, it is a wrong criterion: back to a person. |

When unsure between product defect and wrong criterion, do not choose the one that is cheaper to fix. Show the person the case, the spec line and the behaviour, and ask.

Write the classification to `story.json` as `failure_class` with one sentence of cause and the evidence.

## 5. Fix in the right place

- The fix addresses the cause you named. One change.
- A product fix starts with a test that fails for that cause.
- Then verify (skill `verify-before-claim`) and let the gate run again from its first layer.

## Signs you skipped a step

- You are about to change something without being able to say why it failed.
- You are changing two things at once to see if it helps.
- You are about to edit a test and the reason is that it fails.
- This is the third fix for the same failure.

Each of these means: go back to step 1.

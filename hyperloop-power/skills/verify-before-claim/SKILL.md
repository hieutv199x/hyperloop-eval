---
name: verify-before-claim
description: Run the proving command and read its output before stating that anything passes, is fixed or is complete. Use before reporting a slice, service or story as done, before committing, before handing to a gate, and before telling a person a problem is resolved.
---

# Verify before you claim

A statement about the state of the work is only as good as the last command you ran and read. If you did not run it in this session, after your last change, you do not know (HL-CORE-02).

## Before any claim

1. **Name the command** that would show the claim is true.
2. **Run it**, whole, now. Not an earlier run, not a subset.
3. **Read the output**: exit code, counts of passed, failed and skipped, the first error if any.
4. **Compare** it with the claim.
5. **State the result with the evidence**: the command and the numbers. If the output does not support the claim, report what it does show.

## What counts

| Claim | Needs | Does not count |
| --- | --- | --- |
| Tests pass | Suite output with zero failures, after the last edit | A run before the last edit; "should pass" |
| This case is covered | The test ran red, then green, both recorded | The test passes now |
| Build is fine | Build command exit 0 | Lint passed |
| The defect is fixed | The reproducing test fails without the fix and passes with it | The code was changed |
| The sub-agent finished | Its files exist and the diff shows the work | Its own report |
| The spec is met | Each AC and case checked off against a test result | "All tests are green" |
| The gate passed | The gate's verdict file, written by the script | Your reading of the code |

## Skipped tests are not passes

A run with skipped or ignored tests is reported with the number skipped and which. A case whose test was skipped is not green.

## Wording

Until the command has run, describe what you did, not what is true: "changed the limit check; running the suite" rather than "fixed". Words like "should", "probably" and "looks right" in a status line mean the verification has not happened yet. Do it, then write the line.

## Where this applies in the chain

- End of each slice: the fast suite.
- End of a service: the full suite, then the post-check script.
- After review fixes: the hard gate from layer 1.
- Handoff: reconcile every TestSpec case against the last gate run before writing the commit message or the MR description.

When the result is bad, say so with the output. A failing run reported accurately is more useful to the next stage than a passing one reported from memory.

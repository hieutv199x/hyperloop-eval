---
name: tdd
description: Write each test before the code it proves, one case at a time, at an agreed seam. Use before any production code change in a HyperLoop story - new behaviour, bug fix or behaviour change - on both the full and the lite route.
---

# Test first, one case at a time

A test you never saw fail tells you nothing: it may pass for any implementation, including none. So the order is fixed: the test exists and fails before the code that satisfies it is written (HL-CORE-05).

In HyperLoop the cases are already decided. The TestSpec (or the mini-spec on the lite route) gives each case an id, an expected literal and a seam. Your job in this skill is to turn one case at a time into one failing test, then into passing code.

## The cycle

For one case:

1. **Write the test.** At the case's seam, through the public interface. Name it for the behaviour, and carry the case id in the name or tag. Take the expected value from the spec as a literal.
2. **Run it and read the failure.** It must fail. Then check why:
   - Fails on the assertion, because the behaviour is missing: this is red. Continue.
   - Fails to compile or errors on setup: not red yet. Fix the test until the only thing missing is the behaviour.
   - Passes: the behaviour already exists or the test asserts nothing. Find out which before going on. Do not move to the next case with an unexplained pass.
3. **Write the least code that passes.** Nothing for the next case, no options nobody asked for.
4. **Run the test, then the fast suite.** All green. If another test broke, fix the code now, not the other test.
5. **Evidence.** Both runs are recorded against the case id; the stage file says how.

Then the next case. Do not write several tests ahead: tests written in bulk describe the implementation you imagine, and they stop you from learning from each cycle.

Refactoring is not a step of this cycle. Note what you would change; the review stage decides.

## If code came first

If you notice production code for a case with no failing test behind it: remove that code, write the test, watch it fail, then write the code again. Keeping the code "for reference" while writing the test produces a test shaped by the code, which is the thing this skill prevents.

## What makes the test worth keeping

Read `references/good-tests.md` when writing the first test at a seam, and `references/mocking.md` before introducing any test double. In short:

- Test behaviour through the public boundary. A test that breaks when internals are rearranged without a behaviour change is coupled to the implementation.
- Observe results through the same interface, not through a side door such as querying the table directly.
- Expected values are independent of the code: a literal from the spec or a worked example. Never recompute the expectation the way the code does.
- Replace only what sits outside the system: other services, the clock, randomness. Do not replace your own classes.
- One behaviour per test, so a failure names what broke.

## Bug fixes

A defect routed back from phase 4 starts with a test that reproduces it at the seam. See it fail with the reported symptom, fix, see it pass. To confirm the test guards the fix, revert the fix once and check the test fails again.

## Things you do not do

- Edit a test so it agrees with the code. If the case is wrong, route it; the TestSpec is locked (HL-CORE-06).
- Delete, skip or disable a test to get a green run.
- Loosen an assertion (exact value to "not null", specific error to "any error").
- Add test-only methods or flags to production code.
- Explain a test with a comment (HL-CORE-10). The test's name states the behaviour and carries the case id; if the name cannot say it, the test is doing too much.

A reviewer reads the diff of the tests specifically for these.

<!-- TODO(platform): framework idioms for the stack - test runner, naming and tagging convention for case ids, fixtures and builders, what an integration-style test at an HTTP or messaging seam looks like, test database policy, mutation tool and how to run it on changed lines. These come from the platform skill and test-recipe.yaml. -->

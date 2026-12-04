# Lite route for T0 and T1

Replaces `chain-align`, `chain-devspec-gitprep`, `chain-run`, `chain-code-test` and `chain-review` for small stories. One session, one stop before code, the same gates. `core` still applies in full.

Most stories take this route, so the test discipline here is the same as on the full route. Lite shortens the paperwork, not the red-green loop.

## Load

- Skill `tdd`, before the first edit.
- Skill `verify-before-claim`, before the post-check.
- Skill `code-review` at step 4; `diagnose-failure` and `receive-review` only if the gate or the review returns something.

<!-- TODO(platform): load exactly one platform skill for the service's stack, plus the lite brief (the short list of golden-path rules that apply to small changes). No general skill, no add-ons unless the change rows trigger one. -->

## 1. Mini-spec

Write `$STORY/mini-spec.md`, at most one page:

- **Acceptance criteria**: `AC-n`, each observable and with its failure behaviour.
- **Change list**: the files you expect to touch.
- **Cases**: three to five, each `TC-n` with input, expected value and where that value comes from (FSD line, worked example, a decision). Include at least one boundary and one failure case.
- **Seam**: the one public boundary you will test at, and what testing there misses.
- **Questions**: only decisions you cannot look up, with your recommended answer.

Run `git-prep.sh apply --here`.

## 2. The stop

One message: tier and reasons, the questions, the mini-spec. Wait for approval. After approval the cases are locked (HL-CORE-06); the gate records the mini-spec hash.

## 3. Build

One slice per case, in order, each through skill `tdd`. Tests carry the case id; both runs of each case are recorded as evidence. Commit each slice, tests and code together.

If the story needs a second service, a contract change or a schema migration, it is not lite: raise the tier (HL-CORE-07) and go to `chain-align`.

## 4. Verify and hand off

1. Post-check script: scope, skills loaded, cases locked, every case has a test with red before green.
2. Hard gate at service level: unit and mutation on changed lines, contract check against the published definition.
3. Review with skill `code-review`, fresh-context reviewer, including the diff of the tests.
4. Write the MR description with skill `write-mr`. Stop 3: show the verdict and review result; on approval push and create one MR. The approver is not the operator.
5. Close: skill `retro` if the story needed more than one gate run or raised its tier; then delete `$STORY`.

<!-- TODO(platform): same tooling markers as chain-review (mutation tool, contract diff, MR integration). -->

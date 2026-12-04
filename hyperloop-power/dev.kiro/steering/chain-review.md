# Stage: Verify and Handoff

Phases 4 and 5. Scripts and a fresh-context reviewer judge the work. The session that wrote the code does not grade it.

Where this runs: in the service chat when the story has one service; in a new story-verify chat when it has several. In the story-verify chat, first dispatch the flow tests (`chain-code-test`, "Tests that are not written in this chat"), then run the gate per service and for the story.

Skills are loaded when needed, not up front: `code-review` at step 2; `diagnose-failure` only if the gate fails; `receive-review` only if the review returns findings; `verify-before-claim` and `write-mr` at phase 5; `retro` when closing the story. Flow tests are dispatched with skill `delegate`.

## Phase 4, step 1: hard gate

Run `hyperloop_quality.py` for the service (and for the story when more than one service changed). It runs in layers and stops at the first layer that fails:

1. **Unit.** Tests pass; each TestSpec case has a test; red-before-green evidence exists; mutation on changed lines, scored per case. A case whose tests kill no mutant is marked weak.
2. **Contract.** Interface diff against the published definition; breaking-change check; message schema compatibility.
3. **Flow and UI.** Only when the story spans services or has screens. Needs an environment.
4. **Regression.** Tests selected from the graph for the changed code and its callers.

<!-- TODO(platform): tool per layer and per stack (mutation tool, contract diff tool, UI runner), thresholds, and which layers block versus warn on stacks where the tool is immature. -->

Output: `story.json`, `report.md`, `story-verdict.json`. A verdict of BLOCK or FAIL stops the chain here; do not start Review.

On failure, load skill `diagnose-failure` and follow its routing. Do not edit a test to make the gate pass (HL-CORE-06).

## Phase 4, step 2: review

Load skill `code-review`. It dispatches a reviewer sub-agent with a fresh context.

<!-- TODO(platform): load the golden-path index (platform-index) for the Standards axis, so findings cite rule ids (GP-xxx for golden path, PF-xxx for platform). -->

The reviewer returns `must_fix` (each with a rule id and a file reference), `should_fix`, and `files_reviewed`. Any `must_fix` returns the story to phase 3.

Handle the findings with skill `receive-review`: verify each against the code before acting, fix what is right, and answer with evidence what is not.

After fixes, the hard gate runs again from layer 1. A fix that was not re-gated is not a fix.

## Phase 5: handoff

1. **Reconcile.** Every case in the TestSpec is green in the last gate run, or has a waiver signed by a person. List waivers in the MR description.
2. **Describe.** Slices were committed during Build and review fixes as they were made; no new commit is needed here. Write the MR description with skill `write-mr`.
3. **Stop 3.** Show the person the verdict, the review result and the waivers. On approval: push, create the merge request, record it with `platform.py mr-record`. The approver must not be the operator of this session.

<!-- TODO(platform): MR target, template, labels and the mr-record integration are platform/tooling specific. -->

For a story across repos: one MR per repo, linked by `changeset.json`, merged together.

## Closing the story

After the MR is created: run skill `retro` and keep `retro.md`; copy the approved DevSpec and TestSpec and a summary of the evidence to their permanent place, then delete `$STORY`. Nothing in the story area is needed after that.

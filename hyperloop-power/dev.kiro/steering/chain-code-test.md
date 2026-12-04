# Stage: Build, slice by slice

Phase 3. Code and tests are produced together. There is no "write the code, then add tests" step anywhere in this stage.

## The slice loop

Take the slices from `plan.json` in order (`implement`, `references/building.md`). Take each slice's cases one at a time through skill `tdd`, which owns the red-green cycle. This file adds only what the stage requires around it:

- **Case ids on tests.** Each test carries its case id in its name or tag, so a script can match tests to the TestSpec.
- **Evidence.** Each case has two recorded runs, the failing one and then the passing one, each with slice id, case id, command, exit code and time.

<!-- TODO(script): the evidence must be written by a runner script (wrap the test command; append to $STORY/run/{service}/evidence.jsonl), not by the agent. Until that script exists, paste the command and the last lines of its output into slice-log.md for both the red and the green run; the post-check treats that as weaker evidence. -->

<!-- TODO(platform): test idioms and commands. The test framework, naming convention, fixtures, how to tag a test with its case id, and the commands for the fast suite and for mutation on changed lines come from the platform skill and test-recipe.yaml. -->

When a slice needs a file off the change list, or a case looks wrong, follow "When the plan does not survive contact" in `implement`'s building reference.

## Tests that are not written in this chat

Tests that must be independent of the implementation are written by a test-generator sub-agent with a fresh context. It reads the specification, never the diff.

- **Contract tests**, per service, after the service's last slice: from the interface definition (OpenAPI, proto, message schema) and the TestSpec's contract cases.
- **Flow tests across services**, once, dispatched from the story-verify chat at the start of phase 4: from the TestSpec's flow cases and `interfaces.json`. Only when the story touches more than one service. No service chat writes them.

Dispatch with skill `delegate`, using its test-generator brief.

## Before leaving the stage

1. Run the full test suite of the service. Read the output (skill `verify-before-claim`).
2. Run the self-check `story run` for this service.
3. Check every slice is committed (`implement` commits per slice) and the tree is clean. Do not push (HL-CORE-09).
4. Run the post-check script.

<!-- TODO(script): post-check after Build. It must fail the stage when any of these is false: every changed file is on the change list; every required skill appears in the load log; the TestSpec hash is unchanged and no previously passing test was deleted or had assertions removed; every slice has at least one test; every case id of this service has a test; every case has a red run recorded before its green run; the diff adds no comment lines other than tool directives, a required licence header and mandated API documentation (HL-CORE-10). -->

The stage is done when the post-check exits 0 and writes its marker. Report: slices done, cases green, anything recorded as a suspected wrong case, and `degraded` if set.

## Next

Read `chain-review.md`. A story with one service continues in this chat. A story with several services continues in a new story-verify chat once every service chat has finished (see Sessions in `core`); before closing this chat, write the note for it with skill `handoff`.

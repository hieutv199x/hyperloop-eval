# Brief for a test-generator sub-agent

For tests that must not depend on how the code was written: contract tests of one service, and flow tests across services. Fill the braces and send as the whole prompt.

---

Write **{contract | flow}** tests for story `{story}`.

**Cover these cases**: `{TC ids}` from `{story_dir}/TESTSPEC-{story}.md`. Use each case's expected value exactly as written there. Put the case id in the test's name or tag.

**Read**
- `{story_dir}/TESTSPEC-{story}.md`: cases, expected values, seams.
- Interface definitions: `{OpenAPI / proto / message schema paths}`, `interfaces.json`.
- `{repo_path}/test-recipe.yaml`: how tests are laid out and run in this repo.
- Existing tests of the same kind, for layout and helpers only: `{paths}`.

**Do not read**: the production sources changed by this story (`{change-list paths}`) or its diff. The tests are derived from the specification so that they can disagree with the implementation. If a case cannot be written without knowing an internal detail, do not look it up: report the case as not coverable and say what the specification is missing.

**Do not edit**: production code, the TestSpec, or existing tests.

**Write** tests under `{test_path}`.

**Run** them with `{test command}` and report the result as it is. A failing test is a valid outcome: it may have found a defect. Do not adjust an expected value to make a test pass.

**Send back**: files written; per case id, pass, fail or not coverable; for each failure the expected and the actual value; for each not-coverable case, what is missing.

<!-- TODO(platform): the test-generator agent to use for this platform, its authority files, and the stack's contract-test and flow-test tooling. -->

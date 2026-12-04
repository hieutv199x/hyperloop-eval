# Stage: Open a service session

Phase 3 starts here, once per service, in a clean chat. Nothing from the story chat is in your context; everything you need is in `$STORY`.

## Load, in this order

1. Steering `core`, then this file, then `chain-code-test`.
2. Skill `implement`, reference `building.md` only.
3. Skill `tdd`.

<!-- TODO(platform): load the skill stack for this service from plan.json, in order: general skill (language/framework), then platform skill, then add-ons (messaging, workflow engine, test runner). Then the reference files the plan routed by trigger word. Verify each skill's hash against the lock before use. -->

<!-- TODO(platform): read platform-brief.md. It is the only golden-path content in this phase; do not read the full platform-index here. -->

<!-- TODO(platform): UI surfaces. Web with a Figma design: load ui-design. Mobile: load the mobile design and screen-rule packs. -->

Each layer adds only what the previous one does not say: this pack gives the process, the skill stack gives how to do it on this stack, the brief gives the golden-path rules for this story. If two of them state the same rule differently, follow the priority order in `core` and note the duplicate in `slice-log.md` so the packs can be fixed.

If a skill named in `plan.json` cannot be loaded, do not start coding: HL-CORE-08.

## Read

- `handoff/story-to-{service}.md` first: it lists the files below and anything they do not say.
- `DEVSPEC-{story}.md`: decisions and change list.
- `TESTSPEC-{story}.md`: cases, expected values, seams. Check its SHA-256 equals the one in `at-devspec-approved`; a mismatch means it was edited after approval, so stop.
- `spec/{k}-{service}.md` and this service's entry in `plan.json`.
- `decision-summary.md`, `code-map.md`.
- `test-recipe.yaml`: how to build and run tests in this repo.
- Graph and code index for the files on the change list and their callers.

## Before the first edit

State, in a few lines: the branch you are on, the slices in order with their case ids, the seams you will test at, and the exact test command you will use. If the branch is not the story's feature branch, stop.

Then follow `chain-code-test.md`.

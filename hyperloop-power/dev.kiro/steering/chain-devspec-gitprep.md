# Stage: Git prep, DevSpec, TestSpec, Plan

Phase 2, T2 stories. Ends at Stop 2.

## Git prep

Run `git-prep.sh apply --here` in each service repo. It must refuse when the repo is already on another story's `feature/*` branch; if it does, stop and report. Record branch and `base_sha` per repo in the DevSpec's Git base table.

## DevSpec and TestSpec

Load skill `generate-devspec` before writing either file.

<!-- TODO(platform): load the golden-path index (platform-index) here. The DevSpec's platform decisions (PD-xx) must cite the standard they follow or the approved exception. -->

Read: FSD, LLD, `decision-summary.md`, `source-map.json`, `interfaces.json`, graph (callers), code index.

Write to `$STORY`:

- `DEVSPEC-{story}.md`: decisions and the change list.
- `TESTSPEC-{story}.md`: the cases, their expected values and the seams.

The two are written in the same pass. Every AC has at least one case; every case names the slice that will make it pass. A DevSpec without its TestSpec is not ready for Stop 2.

## Plan

Load skill `implement`, reference `planning.md` only, before writing `spec.md` or `plan.json`.

<!-- TODO(platform): skill-stack selection. For each service, choose the stack in order general -> platform -> add-on, route reference files by trigger words found in the change rows, and write platform-brief.md (the golden-path rules that apply to this story, quoted with their rule ids). Phase 3 reads the brief, not the full index. -->

Write to `$STORY`:

- `spec.md` and one `spec/{k}-{service}.md` per service.
- `plan.json`: per service, the skill stack and the ordered slices; each slice lists the case ids it must turn green.
- `platform-brief.md`: only the golden-path rules that apply to this story and the approved exceptions, at most one page (see `implement`, planning reference).

## Gate

Run `spec_check.py --lint`. It must pass before Stop 2. It checks at least: every AC maps to a case, every case maps to a slice, every change row maps to a slice, no slice is without a case.

## Stop 2

Present DevSpec and TestSpec together with: the change list, the case table, the seams with what each catches and misses, and the skill stack per service. Wait.

On approval the gate writes `at-devspec-approved` containing the SHA-256 of the TestSpec. From here HL-CORE-06 applies.

## Next

Phase 3 runs in a new chat per service. Load skill `handoff` and write one note per service. Tell the person which services need a chat and in what order (providers before consumers). Each chat starts with `chain-run.md`.

# Stage: Align (and Design)

Second half of phase 1, T2 stories. Ends at Stop 1.

## Load

- Skill `grill-me`, before writing `questions.md` or `decision-summary.md`.

<!-- TODO(platform): load the golden-path index (platform-index, EA standards) here. Align needs it to spot where the FSD/LLD departs from a standard, so the departure becomes a question instead of a late review finding. -->

## Read

Everything from Intake, plus `interfaces.json` and the graph (callers of each entry point in `code-map.md`).

## Do

1. **Gap analysis.** Compare FSD, LLD and the code as it is. Write `gap-analysis.md`: each gap is one line, tagged as *missing in spec*, *contradiction*, or *spec ahead of code*.
2. **Check the acceptance criteria are testable.** For each `AC-n` ask: is there a value or state to observe? are the boundaries stated? is the failure behaviour stated (error code, message, no side effect)? An AC that fails any of these becomes a question tagged `testable`.
3. **Grill.** Follow skill `grill-me`. Tag each question `business`, `technical` or `testable`. At most 15 questions per round. Facts you can look up are not questions (HL-CORE-03).
4. **Record.** When the frontier is empty, write `decision-summary.md`: every decision with its id `D-n`, the answer, who gave it, and the AC it affects. Add a short "Not decided, assumed" list if anything was assumed; an empty list is the goal.

## Design, only when the story has screens

<!-- TODO(platform): UI stage. Load the ui-design skill and the Figma tooling for web; the mobile packs for iOS/Android. Dispatch the design extractor sub-agent. -->

Whatever the platform tooling, this stage must output, per screen, the list of test ids the UI tests will use. Write them to `design-pack.md` under "Test ids". Phase 3 builds to these ids and phase 4 checks them.

## Stop 1

Present, in one message: the tier with its reasons, the open questions with your recommended answers, and the ACs you rewrote to make them testable. Wait.

After the answers: update `decision-summary.md`, write confirmed facts to `.kb/`, and raise the tier if an answer made the story larger (HL-CORE-07).

## Next

Read `chain-devspec-gitprep.md`.

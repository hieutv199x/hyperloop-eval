# Building: executing the slices

Used in a service chat, after `chain-run` has loaded context.

1. Take the next slice. Restate its goal and cases.
2. Take its cases one at a time through skill `tdd`. That skill owns the cycle; nothing about it is repeated here.
3. After the slice's last case: run the fast suite, then append to `slice-log.md`: slice id, cases green, files touched, anything deferred to review.
4. Commit the slice on the feature branch: tests and code in the same commit, message naming the slice and case ids. This is the only place commits are made during Build.
5. Next slice.

## When the plan does not survive contact

- **A file outside the change list is needed**: stop (HL-CORE-04). Report which file and why.
- **A case seems wrong**: do not bend the test or the code. Log it and route it (skill `diagnose-failure`).
- **The slice is larger than planned**: split it, keep the case-to-slice mapping, note the split in `slice-log.md`.
- **Stuck after three attempts at the same failure**: stop guessing and load skill `diagnose-failure`.

## Finishing a service

Run the full suite and read the result (skill `verify-before-claim`), then hand over to the post-check. Do not describe the work as complete before the post-check has passed.

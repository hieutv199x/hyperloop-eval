---
name: generate-devspec
description: Write the DevSpec and its TestSpec for a story, in one pass, from the decision summary. Use in the Specify stage before writing DEVSPEC-*.md or TESTSPEC-*.md, or when either has to be revised.
---

# DevSpec and TestSpec

Two documents, written together. The DevSpec says what will change. The TestSpec says how anyone will know the change is right. Neither is approved without the other.

Do not interview here. Everything you need was decided in Align; if something is missing, go back and ask rather than deciding inside the spec.

## Order of work

1. **Seams first.** For each service, name the public boundary the story will be tested at: an endpoint, a message handler, a public service method. Prefer a seam that already has tests. Prefer the highest seam that still lets a test fail for one reason. Fewer seams is better. For each seam write one line on what testing there catches and one on what it misses. When an interface is added or changed, or the right seam is unclear, read `references/seams.md`.
2. **Cases.** Walk the acceptance criteria. Each `AC-n` gets cases until its happy path, boundaries and failure behaviour are covered.
3. **Change list.** Only now list the files, derived from what the cases need.
4. **Slices.** Group the change list into vertical slices; each slice makes one or more cases pass end to end.

Working in this order keeps the change list honest: a file that serves no case does not belong on it.

## DevSpec

Use `references/devspec-template.md`. Rules:

- **Decisions carry ids.** `PD-n` for a platform or design decision, each citing the `D-n` or the standard it comes from.
- **The change list is a contract.** Phase 3 may touch only these files (HL-CORE-04). One row per file: path, new or modified, why, slice.
- **Describe behaviour and interfaces, not code.** Signatures, schemas, status codes, messages. No implementation bodies; they go stale and bias the build.
- **State what is out of scope.**

<!-- TODO(platform): platform decisions. Which golden-path rules apply to this change, and where the design departs from one (with the approved exception). Needs the platform-index. -->

## TestSpec

Use `references/testspec-template.md`. One row per case:

- **Id** `TC-n`, the **AC** it proves, and its **type**: happy, boundary, invalid input, state, authorization, channel error.
- **Layer**: unit, contract, flow, or UI. Choose the lowest layer that can prove the case.
- **Expected value and its source.** The value is a literal: a number, a status, an error code, a state. The source is where it comes from: an FSD line, a hand-worked example shown in the document, a `D-n`. An expected value computed the way the code will compute it proves nothing; if you cannot state it without imagining the implementation, the AC is not ready and goes back to Align.
- **Seam** it runs at, and the **slice** that makes it pass.

Also required:

- Past incidents on this service that this change could reintroduce become regression cases.
- For any risk tag in `complexity.json` (money, authorization, customer data), at least one case per tag that would fail if the protection were removed.

## Check before handing over

- Every AC has a case. Every case has an expected literal with a source. Every case has a slice. Every change row has a slice. No slice without a case.
- Read the cases as a tester would: could all of them pass on an implementation that is still wrong? If yes, a case is missing.

## After approval

The TestSpec is locked by hash. Changing it means reopening Stop 2. A change must be necessary, must not weaken a case, and is recorded with its reason.

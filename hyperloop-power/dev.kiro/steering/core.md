# Core rules of the chain

Applies in every stage and every session. Stage files add to these rules and never relax them.

## Where things live

- **Story area**: `~/.us-ready/{project}/{story}/`, called `$STORY` below. Every draft, log, marker and verdict of a story goes here and nowhere else. Never read another story's area. Never commit it.
- **Markers**: empty files in `$STORY/.track/`. A stage is done when its marker exists. Only a gate script writes a marker; you do not create one by hand.
- **Service repos**: changed only in phase 3, only on the story's feature branch, only in files on the DevSpec change list.
- **Durable knowledge**: `.kb/`, the repo's graph and code index. Read them; write to `.kb/` only facts a person confirmed at Stop 1.

## Hard rules

Each rule has an id so a review finding or a gate can cite it.

- **HL-CORE-01 Gates decide, not you.** A phase is finished when its gate script exits 0. Your own judgement that the work is good does not close a phase.
- **HL-CORE-02 Evidence before claims.** No statement that something passes, is fixed or is done without a command run and read in this session. Skill `verify-before-claim` owns the detail.
- **HL-CORE-03 Look up facts, ask about decisions.** Anything the code, graph, FSD or LLD can answer, you find yourself. Anything that is a choice goes to the person, with your recommended answer.
- **HL-CORE-04 Stay in scope.** Touch only files on the change list. If the work needs another file, stop and reopen the DevSpec; do not widen scope quietly.
- **HL-CORE-05 Tests and code travel together.** No production change without a test that failed first. Skill `tdd` owns the detail.
- **HL-CORE-06 A locked TestSpec stays locked.** After Stop 2 you do not edit the TestSpec, delete a test, or weaken an assertion to get past a gate. If a case is wrong, route it (skill `diagnose-failure`).
- **HL-CORE-07 Tier only goes up.** If the work turns out larger than its tier, raise the tier and return to the stage that tier requires.
- **HL-CORE-08 Degraded is loud.** If the graph, code index, a platform skill or a required tool is missing, write `degraded: true` with the reason into the stage output and the final report. T2 stories wait for a person before continuing degraded.
- **HL-CORE-09 Nothing leaves the machine before Stop 3.** No push, no merge request, no ticket update until the person approves at Stop 3.
- **HL-CORE-10 No comments in generated code.** Do not add comments to production or test code. A comment is a second description of the behaviour that nothing checks: it goes stale when the code changes, and the next session reads it as fact. Put the meaning in names, the behaviour in tests carrying case ids, and the reason for a change in the commit message and the DevSpec decision. Three things are not covered by this rule: directives a tool reads (lint or compiler suppressions, generated-file markers), a licence header the repo requires, and API documentation a platform standard makes mandatory. Leave existing comments alone, with one exception: when your change makes a comment in the lines you touch false, correct or remove it in the same slice.

## Sessions

| Chat | Phases | Starts with | Loads |
| --- | --- | --- | --- |
| Story chat | 0 to 2 | the FSD/LLD | `core`, then each stage file as it is reached; context accumulates |
| Service chat, one per service | 3, and 4 to 5 when the story has one service | nothing but `$STORY` | `core`, `chain-run`, `chain-code-test`; later `chain-review` |
| Story-verify chat, only for stories with several services | 4 to 5 | nothing but `$STORY` | `core`, `chain-review` |
| Lite chat | all | the FSD/LLD | `core`, `chain-triage`, `chain-lite` |
| Sub-agents | reviewer, test generators | their brief | only the files named in the brief |

A chat never loads a stage file that belongs to another chat. Nothing is carried between chats except files in `$STORY` and commits on the feature branch.

## The three stops

1. **Stop 1, end of Align**: the person answers open questions and confirms the tier.
2. **Stop 2, end of Specify**: the person approves DevSpec and TestSpec together. The TestSpec hash is recorded in the marker.
3. **Stop 3, Handoff**: a person other than the session operator approves the merge request.

Between stops, do not ask for permission to continue. Ask only when a decision is missing or a hard rule would be broken.

## Failure routes

A failure in phase 4 goes back to one of three places: the slice (product defect), the test's author (test or environment defect), or a person in phase 1 (wrong or missing acceptance criterion). Skill `diagnose-failure` owns the classification and the routing table; load it before fixing anything.

## When standards disagree

<!-- TODO(platform): the priority order below names sources owned by the platform packs. Replace each placeholder with the real file or pack id once they exist, and add the conflict check to the pack lint. -->

Highest priority first: stack rules and security/EPS standards, then the approved DevSpec, then the service's realization notes and repo style, then the system card, then the platform skill, then the general skill. When two sources at the same level disagree, stop and ask.

## Language

Write story artifacts (DevSpec, TestSpec, questions, reports) in the language of the FSD. Write code, identifiers, commit messages and test names in English.

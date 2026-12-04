# HyperLoop chain

Takes one story from FSD/LLD to an approved merge request. Five phases, each closed by a script gate. A person stops the chain three times; everything between stops runs without asking.

## Route

Read `steering/core.md` once per chat. On entering a stage, read that stage's steering file before doing anything else; it says which skill to load and when. Each topic has one owner, so follow pointers instead of expecting a rule to be repeated.

| Chat | Phase and stage | Steering | Skills, loaded when the stage calls for them | Closes with |
| --- | --- | --- | --- | --- |
| Story | 0 Probe, 1 Intake, Triage | `chain-triage` | `delegate` if a fact needs wide reading | `complexity.json` |
| Story | 1 Align | `chain-align` | `grill-me` | **Stop 1**: answers, tier |
| Story | 2 Git prep, DevSpec, TestSpec, Plan | `chain-devspec-gitprep` | `generate-devspec`, `implement` (planning), `handoff` | spec lint, **Stop 2**: spec pack |
| Service, one per service | 3 Build | `chain-run`, `chain-code-test` | `implement` (building), `tdd`, `delegate` for contract tests, `verify-before-claim` | post-check script |
| Service, or story-verify when several services | 4 Verify | `chain-review` | `code-review`; `diagnose-failure`, `receive-review` if needed | verdict PASS, no must-fix |
| Same as phase 4 | 5 Handoff, close | `chain-review` | `verify-before-claim`, `write-mr`, `retro` | **Stop 3**: MR approval |

Tier T0 and T1 leave this route after Triage and follow `steering/chain-lite.md` in the same chat.

Who owns what: the red-green cycle is in `tdd`; slices and commits in `implement`; failure routing in `diagnose-failure`; what counts as evidence in `verify-before-claim`; review axes in `code-review`; sub-agent briefs in `delegate`; notes between chats in `handoff`; the MR text in `write-mr`; lessons from a story in `retro`; hard rules, sessions and stops in `core`. Skill `write-skill` is for people and agents editing the packs, not for a story.

## Platform content is not in this pack

This pack holds process only. Stack rules, platform skills, golden-path standards and platform steering live in separate packs. Every place one of them must be loaded is marked `TODO(platform)` in the steering and skill files, and listed in `TODO-PLATFORM.md`. What a platform pack may and may not contain is in `PLATFORM-CONTRACT.md`. When you reach such a marker and the platform content is not available, say so in the stage output and set `degraded: true`; do not substitute general knowledge silently.

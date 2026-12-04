# Stage: Probe, Intake, Triage

Phase 0 and the first half of phase 1. No skill is loaded in these stages.

## Probe (phase 0)

Before asking the person anything:

1. Run `git-prep.sh probe`. A dirty tree or a wrong branch is reported in the same round as the intake questions, not later.
2. Check the pack: skill hashes must match the pinned lock. On a mismatch, stop and report which skill differs.
3. Check that the graph and code index for each repo exist. Missing: HL-CORE-08.

## Intake

Read: FSD, LLD, `.kb/`, `source-map.json`, graph (locate), code index.

Write to `$STORY`:

- `intake.md`: what the story asks for in five to ten lines, the acceptance criteria as numbered `AC-n`, and anything in the FSD that contradicts the LLD or the code.
- `code-map.md`: services touched, entry points, and callers that would be affected. Every entry cites a file path you actually opened.

Do not propose a solution here.

When a fact needs wide reading (all callers of an entry point, how a downstream service behaves), send an explorer with skill `delegate` and keep only its notes file.

## Triage

<!-- TODO(platform): platform detection. Read gates/stage-gates.json and write the detected platform and surface per service into complexity.json. Detection is "first match wins" today; record which rule matched. -->

Write `$STORY/complexity.json`:

```json
{
  "tier": "T1",
  "risk": ["money"],
  "services": ["transfer-service"],
  "surfaces": ["backend"],
  "reasons": ["one service", "no schema change", "touches limit calculation"],
  "degraded": false
}
```

<!-- ASSUMED: the tier criteria below are a proposal. Replace with the bank's criteria. -->

| Tier | Typical shape |
| --- | --- |
| T0 | One service, no interface or schema change, change list of a few files, no risk tag |
| T1 | One service, may add a field or an internal endpoint, at most one risk tag |
| T2 | More than one service, or a public contract or schema migration, or two or more risk tags |

Risk tags: `money`, `authorization`, `customer-data`. Any risk tag raises a T0 to T1.

When two tiers fit, pick the higher. State the reasons in one line each; the person confirms the tier at Stop 1.

## Next

- T0 or T1: read `chain-lite.md` and follow it. Do not read the other stage files.
- T2: read `chain-align.md`.

# TESTSPEC-{story}: {title}

Locked at approval. Hash recorded in `.track/at-devspec-approved`.

## Seams

| Service | Seam | Catches | Misses |
| --- | --- | --- | --- |
| transfer-service | `POST /transfers` | limit rules, error mapping | persistence detail, concurrency |

## Cases

| Id | AC | Type | Layer | Given / when | Expected (literal) | Source of expected | Seam | Slice |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-01 | AC-1 | happy | unit | | | FSD 4.2 | | S1 |
| TC-02 | AC-1 | boundary | unit | total equals limit | accepted, status 201 | D-3 | | S1 |
| TC-03 | AC-2 | invalid | contract | | 422, code `LIMIT_EXCEEDED` | FSD 4.3 | | S2 |

Types: happy, boundary, invalid, state, authorization, channel-error.
Layers: unit, contract, flow, ui. Use the lowest layer that proves the case.

## Worked examples

Show the arithmetic or the state walk for any expected value that is not copied directly from the FSD.

## Regression cases from past incidents

| Id | Incident | What must not happen again |
| --- | --- | --- |

## Not covered, and why

Cases deliberately left out, with the reason. A reviewer should be able to disagree with this list.

## Change log after lock

| Date | Case | Change | Reason | Approved by |
| --- | --- | --- | --- | --- |

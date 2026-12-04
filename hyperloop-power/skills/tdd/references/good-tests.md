# Telling a good test from a bad one

Examples are pseudocode. The platform skill shows the same ideas in the stack's test framework.

## Behaviour, through the boundary

```
// keeps working when the internals change
test "TC-02 transfer equal to the daily limit is accepted":
    given account A with 0 transferred today and a daily limit of 50_000_000
    when  POST /transfers {from: A, amount: 50_000_000}
    then  status is 201
    and   GET /accounts/A/daily-usage returns 50_000_000
```

```
// breaks on any refactor, proves nothing about behaviour
test "transfer calls limitPolicy.check once":
    mock limitPolicy
    transferService.create(request)
    verify limitPolicy.check was called 1 time with request.amount
```

Signs of the second kind: it mocks a class from the same service, asserts call counts or call order, reaches a private method, or its name describes how instead of what.

## Observe through the interface

```
// side door: passes even if the API cannot read the record back
create transfer; then SELECT * FROM transfers WHERE id = ...; assert row exists

// front door
create transfer; then GET /transfers/{id}; assert amount and status
```

Reading storage directly is acceptable only when the case is about storage itself (a migration, a retention rule).

## Expected values that can disagree with the code

```
// tautology: the test repeats the implementation
expected = amount * feeRate + fixedFee
assert fee(amount) == expected

// independent: a literal from the spec's worked example
assert fee(1_000_000) == 11_000        // FSD 4.2, example 2
```

If the only way to state the expected value is to run the formula, the spec is missing a worked example. Ask for one; do not invent it from the code.

## One reason to fail

A test that checks the status, the body, the audit record and the outgoing message fails without saying which broke. Split by behaviour. Several assertions on one result object are fine.

## Boundaries and failures are cases, not extras

For every rule with a threshold, the TestSpec should have the value just inside, exactly on, and just outside. For every failure case, assert the specific error code and that nothing else changed (no record, no message, no balance movement). If the TestSpec lacks them, that is a finding for Align, not something to add silently.

## Names

`rejects_transfer_over_daily_limit__TC03` reads as a line of specification. `testTransfer3` does not.

# When to use a test double

## Only at the edge of the system

Replace with a double:

- another service you call (REST, gRPC, a queue you publish to)
- third-party APIs
- the clock and randomness
- the file system, when the real one makes the test slow or flaky

Do not replace:

- classes and modules of the service under test
- collaborators you own
- the database, when a test database or container is available: prefer the real thing

A double for something you own hides the integration the test exists to check, and ties the test to the current internal structure.

## Make the edge easy to replace

- Pass external dependencies in; do not construct them deep inside the code under test.
- Give each external operation its own method (`getAccount(id)`, `reserveLimit(...)`) instead of one generic `call(endpoint, options)`. Each double then returns one shape, and the test shows which operations it exercises.
- The double must honour the contract of the real thing: same error codes, same required fields. A double that returns shapes the real service never returns makes tests pass on code that fails in integration. Build doubles from the interface definition where the stack allows it.

## Before adding one

Ask in order:

1. Can the test use the real collaborator? Then use it.
2. Is the thing outside the system? If not, do not double it; test at a higher seam instead.
3. Does the double return what the real dependency would, including its failures? Check against `interfaces.json` or the published definition.

## What a double must never do

- Carry the assertion. "Verify the mock was called" checks the wiring, not the outcome. Assert on what the caller of your service can observe.
- Leak into production code as a flag, a test-only constructor or a special branch.

<!-- TODO(platform): the stack's tools for this - stub server or contract-stub library for REST and gRPC, embedded or containerised broker and database, clock abstraction - and the team's rule on test containers versus in-memory substitutes. -->

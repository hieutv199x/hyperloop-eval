# Choosing seams and shaping interfaces

Open this when the DevSpec adds or changes an interface, or when it is unclear where the story's tests should attach.

## Terms

- **Module**: anything with an interface and something behind it. A function, a class, a package, a service.
- **Interface**: everything a caller must know to use the module: signature, but also invariants, ordering, error modes, required configuration.
- **Seam**: a place where behaviour can be observed or substituted without editing the code there. Tests attach at seams.
- **Depth**: how much behaviour sits behind how little interface. A deep module gives callers and tests a lot for a small surface. A shallow one makes the caller know almost as much as the implementation does.

## Picking the seam for a story

1. **Prefer a seam that already exists and already has tests.** New seams are new surface to maintain.
2. **Prefer the highest seam that still fails for one reason.** An endpoint or a message handler exercises validation, rules and mapping together, which is what the acceptance criteria describe. Go lower only when a case needs many combinations that would be slow or unclear from the top (a calculation with ten boundary values belongs at the rule's own interface).
3. **Fewer seams.** One per service is the aim. Each extra seam should be justified by cases that cannot be expressed at the first.
4. **Write down what each seam misses.** Testing at the endpoint misses concurrency and persistence detail; testing at the rule misses wiring and error mapping. The misses decide whether a contract or flow case is needed.

## Shaping a new or changed interface

- **Small surface, clear errors.** Each operation does one thing a caller wants; each failure has a distinct, documented code.
- **External dependencies come in from outside**, so a test can stand in for them at the system's edge without touching internals.
- **Hide decisions likely to change** (storage, the downstream provider, the algorithm) behind the interface; expose what callers rely on.
- **Do not add a layer that only forwards.** A module whose interface is as wide as what it wraps adds a name and nothing else.
- **Do not generalise for needs the story does not have.**

## Signs the seam is wrong

- A case can only be written by replacing one of the service's own classes.
- A test has to read storage directly to see the result.
- A small change in behaviour would break tests at three different levels.
- The expected value cannot be stated without describing internal steps.

Each of these goes back into the DevSpec as a change to the seam or the interface, before Stop 2, not into the tests as a workaround.

<!-- TODO(platform): the platform's standard seams (controller, handler, use-case interface, workflow activity) and which layer its conventions expect tests at. -->

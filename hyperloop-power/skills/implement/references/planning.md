# Planning: from approved intent to slices

Used in the story chat, after DevSpec and TestSpec are drafted.

## Slices

A slice is a thin, complete path through the system that makes at least one TestSpec case pass and leaves the service working. Not a layer: "all the repositories" is not a slice; "reject a transfer over the daily limit, end to end" is.

- Order slices so each builds on the last and the first is the simplest path that proves the wiring.
- A slice lists its case ids, the files it touches (a subset of the change list) and what it depends on.
- A slice that would take more than a few red-green cycles is too large; split it by case.
- Across services, providers come before consumers.

## What the plan must contain

Whoever executes the plan starts with an empty context. Write for that reader.

- `spec/{k}-{service}.md`: for each slice, the goal in one line, the interfaces it adds or changes (exact signatures and shapes from the DevSpec), the seam its tests run at, and the cases in the order to take them.
- `plan.json`: the machine-readable form.

<!-- ASSUMED: this plan.json shape is a proposal; align it with what spec_check.py and the hooks already read. -->

```json
{
  "story": "PROJ-123",
  "services": [
    {
      "name": "transfer-service",
      "skills": ["TODO(platform): general", "TODO(platform): platform", "TODO(platform): add-on"],
      "refs": [],
      "test_cmd": "from test-recipe.yaml",
      "slices": [
        {"id": "S1", "goal": "accept a transfer within the daily limit", "cases": ["TC-01", "TC-02"], "files": ["..."], "after": []}
      ]
    }
  ]
}
```

<!-- TODO(platform): fill "skills" in the order general -> platform -> add-on, and "refs" by matching trigger words in the change rows against each skill's reference index. -->

`platform-brief.md` holds only what a build session cannot get from its skill stack: the golden-path rules (`GP-`) that apply to this story, one line each with the change rows they affect, and the exceptions approved in the DevSpec. At most one page. It does not repeat platform-skill rules (`PF-`) or anything from this pack.

## Self-check of the plan

- Every case id appears in exactly one slice. Every change-list file appears in at least one slice.
- No step says "handle errors appropriately" or "add tests": name the error, name the case.
- Names are consistent: a type or method called one thing in slice 1 is not called something else in slice 3.

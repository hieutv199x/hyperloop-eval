# Brief for the reviewer sub-agent

Fill the braces, then send this as the whole prompt.

---

You are reviewing a change you did not write. You have no other context; read only the files listed here.

**Change**
- Repo: `{repo_path}`, branch `{branch}`
- Diff: `git diff {base_sha}..HEAD`
- Commits: `git log {base_sha}..HEAD --oneline`
- Test files in the diff: `{test_paths}`

**What was approved**
- `{story_dir}/DEVSPEC-{story}.md` (acceptance criteria, decisions, change list)
- `{story_dir}/TESTSPEC-{story}.md` (cases with expected literals; locked, hash `{testspec_hash}`). On the lite route both are replaced by `{story_dir}/mini-spec.md`.
- `{story_dir}/decision-summary.md`

**Evidence from the gate**
- `{story_dir}/story-verdict.json`, `{story_dir}/report.md`
- `{story_dir}/run/{service}/evidence.jsonl`

**Standards**
- `{standards_paths}`

**Report on three axes, separately. Do not merge or rank across them.**

1. *Spec*: requirements missing or partial; behaviour not asked for; behaviour implemented wrongly; files changed outside the change list. Quote the AC, decision or change row for each finding.
2. *Standards*: each breach with its rule id and the line. Design smells may be listed as judgement calls. Skip what tooling enforces.
3. *Tests*: for each case id, is there a test that asserts the expected literal from the TestSpec? Then look at the test diff for removed, skipped or disabled tests, loosened assertions, expectations recomputed from the code, doubles replacing the service's own classes, and cases the gate marked weak. Check the TestSpec hash still matches.

**Output**: JSON with `files_reviewed`, `must_fix`, `should_fix`. Each finding: `axis`, `rule`, `file`, `line`, `finding` (one sentence). A must-fix needs a rule id or a quoted spec item. Then one line per axis: count and the most serious finding. If you could not check something, say what and why. Under 600 words outside the JSON.

Do not fix anything. Do not comment on what is fine beyond listing what you checked.

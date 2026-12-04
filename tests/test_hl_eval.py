import json
from pathlib import Path

import pytest

from hl_eval import cli, collect, config, lint, report, snapshot, task


def make_story(root: Path, name="PROJ-1", attempts=1, verdict="PASS") -> Path:
    s = root / ".us-ready" / name
    (s / ".track").mkdir(parents=True)
    for m in ("at-devspec-approved", "at-delivered"):
        (s / ".track" / m).write_text("")
    (s / "complexity.json").write_text(json.dumps({"tier": "T1"}))
    (s / "run").mkdir()
    (s / "run" / "story-verdict.json").write_text(json.dumps({"verdict": verdict, "attempts": attempts, "degraded": False}))
    (s / "run" / "story.json").write_text(json.dumps({"failure_class": None}))
    (s / "run" / "review.json").write_text(json.dumps({"must_fix": [{"rule": "GP-012"}, {"rule": "GP-012"}, {}]}))
    (s / "spec").mkdir()
    (s / "spec" / "plan.json").write_text(json.dumps({"skills": ["implement", {"name": "java-spring-boot"}]}))
    (s / "run" / "skills-loaded.jsonl").write_text('{"skill": "implement"}\n')
    (s / "repos" / "svc").mkdir(parents=True)
    (s / "repos" / "svc" / "big.bin").write_text("x")
    return s


def test_collect_reads_metrics(tmp_path):
    r = collect.collect(make_story(tmp_path), config.load())
    assert r["tier"] == "T1"
    assert r["gate"] == {"verdict": "PASS", "passed": True, "attempts": 1, "first_pass": True, "failure_class": None}
    assert r["review"] == {"must_fix": 3, "by_rule": {"GP-012": 2, "unknown": 1}}
    assert r["skills"]["missing"] == ["java-spring-boot"]
    assert r["phases"]["specify"]["done"] and not r["phases"]["build"]["done"]
    assert r["missing_sources"] == []


def test_collect_second_attempt_is_not_first_pass(tmp_path):
    r = collect.collect(make_story(tmp_path, attempts=2), config.load())
    assert r["gate"]["first_pass"] is False


def test_collect_tolerates_empty_dir(tmp_path):
    (tmp_path / "S").mkdir()
    r = collect.collect(tmp_path / "S", config.load())
    assert r["gate"]["first_pass"] is None and r["skills"]["loaded"] is None
    assert "story-verdict.json" in r["missing_sources"] and ".track/" in r["missing_sources"]


def test_snapshot_excludes_repos_and_detects_tamper(tmp_path):
    cfg = config.load()
    dest = snapshot.snapshot(make_story(tmp_path), "after-specify", tmp_path / "cp", cfg)
    assert not (dest / "repos").exists()
    assert snapshot.verify(dest) == []
    (dest / "complexity.json").write_text("{}")
    assert any("changed" in p for p in snapshot.verify(dest))
    with pytest.raises(FileExistsError):
        snapshot.snapshot(tmp_path / ".us-ready" / "PROJ-1", "after-specify", tmp_path / "cp", cfg)


def make_pack(root: Path) -> Path:
    a = root / "assets"
    (a / "skills" / "implement").mkdir(parents=True)
    (a / "skills" / "implement" / "SKILL.md").write_text("Follow GP-012 and PF-JSB-007.")
    (a / "steering").mkdir()
    (a / "steering" / "core.md").write_text("GP-012 applies.")
    return a


def test_lint_lock_and_drift(tmp_path):
    cfg, a = config.load(), make_pack(tmp_path)
    first = lint.lint(a, cfg)
    assert first["ok"] and [f["code"] for f in first["findings"]] == ["no-lock"]
    assert first["rules"]["GP-012"] == ["skills/implement/SKILL.md", "steering/core.md"]
    lint.lint(a, cfg, write_lock=True)
    assert lint.lint(a, cfg)["findings"] == []
    (a / "skills" / "implement" / "SKILL.md").write_text("changed")
    drift = lint.lint(a, cfg)
    assert not drift["ok"] and drift["findings"][0]["code"] == "skill-drift"


def test_lint_size_limits(tmp_path):
    cfg, a = config.load(), make_pack(tmp_path)
    (a / "steering" / "core.md").write_text("x" * 28001)
    (a / "skills" / "implement" / "SKILL.md").write_text("x" * 28001)
    codes = {f["code"]: f["level"] for f in lint.lint(a, cfg)["findings"]}
    assert codes["steering-too-large"] == "error" and codes["skill-large"] == "warn"


def make_task(tmp_path: Path) -> Path:
    tasks = tmp_path / "tasks"
    root = task.new_task(tasks, "TRF-0001", "PROJ-1", "T1", "backend", ["svc@a1b2c3d"], "regression", "dev", ["GP-012"])
    snapshot.snapshot(make_story(tmp_path), "after-specify", root / "checkpoints", config.load())
    (root / "answers.json").write_text(json.dumps({"tier": "T1"}))
    (root / "gold.diff").write_text("diff --git a/x b/x\n")
    (root / "hidden-tests" / "TransferTest.java").write_text("class TransferTest {}")
    (root / "injected-bugs" / "bug-01.diff").write_text("diff\n")
    return tasks


def test_task_validates_when_complete(tmp_path):
    result = task.validate_all(make_task(tmp_path))
    assert result["ok"] and result["findings"] == []
    assert result["counts"]["tier"] == {"T1": 1}


def test_new_task_fails_until_filled(tmp_path):
    task.new_task(tmp_path / "tasks", "T-1", "PROJ-2", "T0", "backend", ["svc@abcdef1"], "capability", "dev", [])
    codes = {f["code"] for f in task.validate_all(tmp_path / "tasks")["findings"]}
    assert {"no-start", "gold-diff", "hidden-tests"} <= codes


def test_task_detects_leak_and_bad_sha(tmp_path):
    tasks = make_task(tmp_path)
    root = tasks / "TRF-0001"
    (root / "checkpoints" / "after-specify" / "TransferTest.java").write_text("leak")
    (root / "task.yaml").write_text((root / "task.yaml").read_text().replace("a1b2c3d", "HEAD"))
    codes = {f["code"] for f in task.validate_all(tasks)["findings"]}
    assert {"leak", "base-sha"} <= codes


def test_cli_end_to_end(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    story = make_story(tmp_path)
    assert cli.main(["collect", str(story)]) == 0
    assert cli.main(["report"]) == 0
    out = capsys.readouterr().out
    assert "First-pass rate: 1/1" in out and "GP-012: 2" in out
    assert cli.main(["run"]) == 2
    assert cli.main(["collect", str(tmp_path / "nope")]) == 1


def test_report_empty(tmp_path):
    assert "No live_story or graded_run results" in report.report(tmp_path)


# --- inputs/, global root, grade ---

import subprocess

from hl_eval import grade
from hl_eval.util import resolve_story


def test_task_valid_with_inputs_instead_of_checkpoint(tmp_path):
    root = task.new_task(tmp_path / "tasks", "T-2", "PROJ-3", "T0", "backend", ["svc@abcdef1"], "capability", "dev", [])
    (root / "inputs" / "us.md").write_text("As a user...")
    (root / "inputs" / "devspec.md").write_text("# DevSpec")
    (root / "answers.json").write_text('{"tier": "T0"}')
    (root / "gold.diff").write_text("diff --git a/a.py b/a.py\n")
    (root / "hidden-tests" / "test_a.py").write_text("def test(): pass")
    (root / "injected-bugs" / "01.diff").write_text("x")
    assert task.validate_all(tmp_path / "tasks")["findings"] == []
    (root / "inputs" / "gold.diff").write_text("leak")
    assert "leak" in {f["code"] for f in task.validate_all(tmp_path / "tasks")["findings"]}


def test_resolve_story_uses_global_root(tmp_path):
    cfg = config.load()
    cfg["us_ready_root"] = str(tmp_path / "global")
    (tmp_path / "global" / "proj" / "PROJ-9").mkdir(parents=True)
    assert resolve_story("proj/PROJ-9", cfg) == tmp_path / "global" / "proj" / "PROJ-9"
    with pytest.raises(NotADirectoryError):
        resolve_story("PROJ-404", cfg)


def test_gold_files_parses_both_header_styles():
    text = "diff --git a/src/A.java b/src/A.java\n--- a/src/A.java\n+++ b/src/A.java\n+++ b/src/B.java\n"
    assert grade.gold_files(text) == ["src/A.java", "src/B.java"]


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                   check=True, capture_output=True)


def make_graded_setup(tmp_path, value):
    repo = tmp_path / "svc"
    repo.mkdir()
    git(repo, "init", "-q")
    (repo / "calc.py").write_text("LIMIT = 0\n")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "base")
    base = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    (repo / "calc.py").write_text(f"LIMIT = {value}\n")
    (repo / "extra.py").write_text("")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "agent work")
    root = task.new_task(tmp_path / "tasks", "T-3", "PROJ-4", "T1", "backend", [f"svc@{base}"], "regression", "dev", [])
    (root / "gold.diff").write_text("diff --git a/calc.py b/calc.py\ndiff --git a/docs.md b/docs.md\n")
    (root / "hidden-tests" / "check.py").write_text("import calc, sys\nsys.exit(0 if calc.LIMIT == 5 else 1)\n")
    return root, repo


def test_grade_pass_and_file_comparison(tmp_path):
    root, repo = make_graded_setup(tmp_path, 5)
    r = grade.grade(root, repo, test_cmd="python3 check.py")
    assert r["hidden_tests"]["passed"] is True and r["hidden_tests"]["copied"] == 1
    assert r["files"]["missing"] == ["docs.md"] and r["files"]["extra"] == ["extra.py"] and r["files"]["recall"] == 0.5
    assert not (repo / "check.py").exists()  # the user's checkout is untouched
    assert "wt" not in subprocess.run(["git", "-C", str(repo), "worktree", "list"], capture_output=True, text=True).stdout


def test_grade_fail_and_no_cmd(tmp_path):
    root, repo = make_graded_setup(tmp_path, 4)
    assert grade.grade(root, repo, test_cmd="python3 check.py")["hidden_tests"]["passed"] is False
    r = grade.grade(root, repo)
    assert r["hidden_tests"]["passed"] is None and any("no test command" in n for n in r["notes"])


def test_cli_grade_and_report(tmp_path, capsys, monkeypatch):
    root, repo = make_graded_setup(tmp_path, 5)
    monkeypatch.chdir(tmp_path)
    assert cli.main(["grade", "T-3", "--repo-dir", str(repo), "--test-cmd", "python3 check.py"]) == 0
    assert cli.main(["report"]) == 0
    out = capsys.readouterr().out
    assert "hidden tests: PASS" in out and "| T-3 | T1 | svc | 1 | pass | 1/2 | 1 |" in out
    assert "every trial: 1/1" in out


# --- restore, affected, agent tests, gate-check, compare ---

from hl_eval import affected, compare, gatecheck


def sha(repo, ref="HEAD"):
    return subprocess.run(["git", "-C", str(repo), "rev-parse", ref], capture_output=True, text=True).stdout.strip()


def diff_of(repo, a, b):
    return subprocess.run(["git", "-C", str(repo), "diff", a, b], capture_output=True, text=True).stdout


def make_paired_setup(tmp_path, agent_test="import calc, sys\nsys.exit(0 if calc.LIMIT == 5 else 1)\n"):
    """base LIMIT=0; gold LIMIT=5; a bug branch LIMIT=4; agent branch with its own test."""
    repo = tmp_path / "svc"
    repo.mkdir()
    git(repo, "init", "-q")
    (repo / "calc.py").write_text("LIMIT = 0\n")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "base")
    base = sha(repo)
    (repo / "calc.py").write_text("LIMIT = 5\n")
    git(repo, "commit", "-qam", "gold")
    gold = sha(repo)
    (repo / "calc.py").write_text("LIMIT = 4\n")
    git(repo, "commit", "-qam", "bug")
    bug = sha(repo)
    git(repo, "checkout", "-q", "-b", "agent", gold)
    (repo / "test_calc.py").write_text(agent_test)
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "agent work")
    root = task.new_task(tmp_path / "tasks", "T-9", "PROJ-9", "T1", "backend", [f"svc@{base}"], "regression", "dev", [])
    (root / "gold.diff").write_text(diff_of(repo, base, gold))
    (root / "hidden-tests" / "check.py").write_text("import calc, sys\nsys.exit(0 if calc.LIMIT == 5 else 1)\n")
    (root / "injected-bugs" / "off-by-one.diff").write_text(diff_of(repo, gold, bug))
    return root, repo


def test_restore_roundtrip_and_refusals(tmp_path):
    cfg = config.load()
    cp = snapshot.snapshot(make_story(tmp_path), "after-specify", tmp_path / "cp", cfg)
    safe = tmp_path / "root"
    dest = snapshot.restore(cp, safe / "PROJ-2", safe)
    assert (dest / "spec" / "plan.json").is_file() and not (dest / "manifest.json").exists()
    with pytest.raises(FileExistsError):
        snapshot.restore(cp, dest, safe)
    (dest / "stale.txt").write_text("x")
    snapshot.restore(cp, dest, safe, force=True)
    assert not (dest / "stale.txt").exists()
    outside = tmp_path / "elsewhere"
    outside.mkdir()
    (outside / "keep.txt").write_text("x")
    with pytest.raises(ValueError):
        snapshot.restore(cp, outside, safe, force=True)
    assert (outside / "keep.txt").exists()
    (cp / "complexity.json").write_text("{}")
    with pytest.raises(ValueError):
        snapshot.restore(cp, safe / "PROJ-3", safe)


def test_affected_maps_files_to_phases(tmp_path):
    cfg = config.load()
    r = affected.affected(["skills/tdd/SKILL.md", "skills/java-spring-boot/SKILL.md", "README.md"], cfg, make_task(tmp_path))
    by_file = {f["file"]: f["phases"] for f in r["files"]}
    assert by_file == {"skills/tdd/SKILL.md": ["build"], "skills/java-spring-boot/SKILL.md": ["build"], "README.md": []}
    assert [p["phase"] for p in r["plan"]] == ["build"] and r["plan"][0]["tasks_ready"] == ["TRF-0001"]
    assert not r["full_chain_needed"]
    core = affected.affected(["dev.kiro/steering/core.md"], cfg)
    assert core["full_chain_needed"] and "full-chain run" in affected.render(core)
    assert "Nothing to re-run" in affected.render(affected.affected(["README.md"], cfg))


def test_agent_tests_verdicts(tmp_path):
    root, repo = make_paired_setup(tmp_path)
    r = grade.grade(root, repo, test_cmd="python3 test_calc.py", agent_tests=True)
    assert r["agent_tests"]["files"] == ["test_calc.py"] and r["agent_tests"]["verdict"] == "ok"
    assert r["agent_tests"]["on_base"]["passed"] is False and r["agent_tests"]["on_gold"]["passed"] is True


@pytest.mark.parametrize("body,verdict", [("import sys\nsys.exit(0)\n", "vacuous"),
                                          ("import sys\nsys.exit(1)\n", "coupled")])
def test_agent_tests_bad_verdicts(tmp_path, body, verdict):
    root, repo = make_paired_setup(tmp_path, agent_test=body)
    assert grade.grade(root, repo, test_cmd="python3 test_calc.py", agent_tests=True)["agent_tests"]["verdict"] == verdict


def test_gate_check_caught_and_missed(tmp_path):
    root, repo = make_paired_setup(tmp_path)
    r = gatecheck.gate_check(root, repo, gate_cmd="python3 check.py")
    assert r["clean"]["passed"] and (r["caught"], r["total"]) == (1, 1) and r["bugs"][0]["caught"] is True
    weak = gatecheck.gate_check(root, repo, gate_cmd="true")
    assert (weak["caught"], weak["total"]) == (0, 1)
    own = gatecheck.gate_check(root, repo, gate_cmd="python3 test_calc.py", agent_ref="agent")
    assert own["caught"] == 1 and own["tests_from"].startswith("agent tests")
    broken = gatecheck.gate_check(root, repo, gate_cmd="false")
    assert not broken["clean"]["passed"] and broken["bugs"] == []
    assert "wt" not in subprocess.run(["git", "-C", str(repo), "worktree", "list"], capture_output=True, text=True).stdout


def graded(passed, tokens=None, minutes=None, trial=1, task_id="T-1"):
    return {"kind": "graded_run", "task": task_id, "repo": "svc", "trial": trial,
            "hidden_tests": {"passed": passed}, "files": {"extra": []},
            "cost": {"tokens": tokens, "minutes": minutes, "diff_lines": 10, "gate_attempts": None, "pack_chars": None}}


def write_runs(d, runs):
    d.mkdir(parents=True)
    for i, r in enumerate(runs):
        (d / f"r{i}.json").write_text(json.dumps(r))
    return d


def test_compare_weighs_benefit_against_cost(tmp_path):
    before = write_runs(tmp_path / "b", [graded(False, 100000, 10), graded(True, 100000, 10, trial=2)])
    dearer = write_runs(tmp_path / "a1", [graded(True, 150000, 12), graded(True, 150000, 12, trial=2)])
    c = compare.compare(before, dearer)
    assert c["counts"]["improved"] == 1 and c["cost_direction"] == "up"
    tokens = next(k for k in c["costs"] if k["field"] == "tokens")
    assert round(tokens["pct"]) == 50 and c["reading"][0].startswith("Gain at a cost")
    text = compare.render(c)
    assert "| T-1 | svc | 50% -> 100% |" in text and "| Tokens per run | 100,000 | 150,000 | +50% |" in text

    same_dearer = write_runs(tmp_path / "a2", [graded(False, 150000, 10), graded(True, 150000, 10, trial=2)])
    assert compare.compare(before, same_dearer)["reading"][0] == "Same results, more expensive. Do not keep the change."
    worse = write_runs(tmp_path / "a3", [graded(False, 50000, 5)])
    assert compare.compare(before, worse)["reading"][0].startswith("Worse")
    no_cost = write_runs(tmp_path / "a4", [graded(True), graded(True, trial=2)])
    r = compare.compare(write_runs(tmp_path / "b2", [graded(False)]), no_cost)
    assert r["costs"][0]["pct"] is None and any("Record cost" in line for line in r["reading"])
    other = write_runs(tmp_path / "a5", [graded(True, task_id="T-2")])
    assert compare.compare(before, other)["reading"] == ["Nothing to compare: the two result sets share no task."]


def test_cli_stage_commands(tmp_path, capsys, monkeypatch):
    root, repo = make_paired_setup(tmp_path)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "hl-eval.config.json").write_text(json.dumps({"us_ready_root": str(tmp_path / "root")}))
    snapshot.snapshot(make_story(tmp_path), "after-specify", root / "checkpoints", config.load())
    assert cli.main(["restore", "T-9", "--phase", "after-specify", "--story", "PROJ-7"]) == 0
    assert (tmp_path / "root" / "PROJ-7" / "spec" / "plan.json").is_file()
    assert cli.main(["affected", "skills/tdd/SKILL.md"]) == 0
    assert cli.main(["gate-check", "T-9", "--repo-dir", str(repo), "--gate-cmd", "python3 check.py"]) == 0
    for label, tokens in (("base", "1000"), ("new", "2000")):
        assert cli.main(["grade", "T-9", "--repo-dir", str(repo), "--test-cmd", "python3 test_calc.py", "--agent-tests",
                         "--tokens", tokens, "--minutes", "3", "--out", f"results/{label}"]) == 0
    assert cli.main(["compare", "results/base", "results/new"]) == 0
    assert cli.main(["report"]) == 0
    out = capsys.readouterr().out
    assert "caught 1/1" in out and "agent tests: ok" in out and "Re-run phase: build" in out
    assert "Same results, more expensive" in out and "| Tokens per run | 1,000 | 2,000 | +100% |" in out
    assert "# Gate checks (1)" in out
    saved = json.loads(next((tmp_path / "results" / "new").rglob("*.json")).read_text())
    assert saved["cost"]["tokens"] == 2000 and saved["cost"]["diff_lines"] == 4

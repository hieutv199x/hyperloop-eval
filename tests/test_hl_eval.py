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

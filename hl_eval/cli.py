from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import collect as collect_mod
from . import config, lint as lint_mod, report as report_mod, snapshot as snap, task as task_mod
from . import affected as affected_mod, compare as compare_mod, gatecheck as gate_mod
from . import grade as grade_mod
from .gitwt import git
from .util import resolve_story, write_json


def _print_findings(findings: list[dict]) -> None:
    for f in findings:
        where = f.get("path") or f.get("task")
        print(f"{f['level'].upper():5} {f['code']:22} {where}: {f['message']}")


def cmd_collect(a, cfg) -> int:
    result = collect_mod.collect(resolve_story(a.story_dir, cfg), cfg)
    out = Path(a.out) / "live" / f"{result['story']}.json"
    write_json(out, result)
    print(f"wrote {out}")
    if result["missing_sources"]:
        print("not found: " + ", ".join(result["missing_sources"]))
    return 0


def cmd_snapshot(a, cfg) -> int:
    out = Path(a.tasks) / a.task / "checkpoints" if a.task else Path(a.out)
    dest = snap.snapshot(resolve_story(a.story_dir, cfg), a.phase, out, cfg, force=a.force)
    print(f"wrote {dest}")
    return 0


def cmd_lint(a, cfg) -> int:
    result = lint_mod.lint(Path(a.assets_dir), cfg, write_lock=a.write_lock)
    if a.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        _print_findings(result["findings"])
        print(f"{len(result['skills'])} skills, {len(result['rules'])} rule ids, "
              f"{'OK' if result['ok'] else 'FAILED'}")
    return 0 if result["ok"] else 1


def cmd_task_new(a, cfg) -> int:
    root = task_mod.new_task(Path(a.tasks), a.id, a.story, a.tier, a.surface, a.repo, a.kind, a.split, a.rule)
    print(f"created {root}")
    return 0


def cmd_task_validate(a, cfg) -> int:
    result = task_mod.validate_all(Path(a.tasks))
    if a.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        _print_findings(result["findings"])
        print(f"{result['total']} tasks {result['counts']}, {'OK' if result['ok'] else 'FAILED'}")
    return 0 if result["ok"] else 1


def cmd_grade(a, cfg) -> int:
    result = grade_mod.grade(Path(a.tasks) / a.task, Path(a.repo_dir), repo_name=a.repo, ref=a.ref,
                             test_cmd=a.test_cmd, timeout=a.timeout, trial=a.trial,
                             agent_tests=a.agent_tests, cfg=cfg)
    if a.story:
        result["live"] = collect_mod.collect(resolve_story(a.story, cfg), cfg)
    stat = git(Path(a.repo_dir), "diff", "--numstat", result["base_sha"], result["graded_sha"])
    diff_lines = sum(int(n) for line in stat.splitlines() for n in line.split("\t")[:2] if n.isdigit())
    pack_chars = None
    if a.pack:
        pack_chars = sum(lint_mod.lint(Path(a.pack), cfg)["sizes"].values())
    result["cost"] = {"tokens": a.tokens, "minutes": a.minutes, "diff_lines": diff_lines,
                      "gate_attempts": ((result.get("live") or {}).get("gate") or {}).get("attempts"),
                      "pack_chars": pack_chars}
    out = Path(a.out) / "graded" / f"{result['task']}__{result['repo']}__t{a.trial}.json"
    write_json(out, result)
    ht, f = result["hidden_tests"], result["files"]
    print(f"wrote {out}")
    print(f"hidden tests: {'not run' if ht['passed'] is None else ('PASS' if ht['passed'] else 'FAIL')}; "
          f"gold files touched: {len(f['gold']) - len(f['missing'])}/{len(f['gold'])}; extra files: {len(f['extra'])}")
    at = result.get("agent_tests")
    if at:
        print(f"agent tests: {at['verdict']} ({len(at['files'])} files)")
    if a.tokens is None and a.minutes is None:
        print("note: no cost recorded (--tokens, --minutes); compare will not be able to weigh cost")
    for note in result["notes"]:
        print(f"note: {note}")
    return 0


def cmd_gate_check(a, cfg) -> int:
    result = gate_mod.gate_check(Path(a.tasks) / a.task, Path(a.repo_dir), repo_name=a.repo, gate_cmd=a.gate_cmd,
                                 agent_ref=a.agent_ref, timeout=a.timeout, cfg=cfg)
    out = Path(a.out) / "gate" / f"{result['task']}__{result['repo']}.json"
    write_json(out, result)
    print(f"wrote {out}")
    print(f"tests from: {result['tests_from']}")
    print(f"clean code: {'PASS' if result['clean']['passed'] else 'FAIL'}")
    for b in result["bugs"]:
        state = "did not apply" if not b["applied"] else ("caught" if b["caught"] else "MISSED")
        print(f"  {b['name']}: {state}")
    print(f"caught {result['caught']}/{result['total']}")
    for note in result["notes"]:
        print(f"note: {note}")
    return 0 if result["clean"]["passed"] else 1


def cmd_restore(a, cfg) -> int:
    checkpoint = Path(a.tasks) / a.task / "checkpoints" / a.phase
    direct = Path(a.story).expanduser()
    root = Path(cfg["us_ready_root"]).expanduser()
    dest = direct if (direct.is_absolute() or direct.exists()) else root / a.story
    print(f"restored {snap.restore(checkpoint, dest, root, force=a.force)}")
    return 0


def cmd_affected(a, cfg) -> int:
    files = list(a.files)
    if a.git:
        files += [f for f in git(Path(a.pack), "diff", "--name-only", a.git, "--", ".").splitlines() if f]
    if not files:
        raise ValueError("no files given (pass paths, or --git REF with --pack DIR)")
    result = affected_mod.affected(files, cfg, Path(a.tasks))
    print(json.dumps(result, indent=2, ensure_ascii=False) if a.json else affected_mod.render(result), end="")
    return 0


def cmd_compare(a, cfg) -> int:
    for d in (a.before, a.after):
        if not Path(d).is_dir():
            raise NotADirectoryError(d)
    result = compare_mod.compare(Path(a.before), Path(a.after))
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n" if a.json else compare_mod.render(result)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"wrote {a.out}")
    else:
        print(text, end="")
    return 0


def cmd_report(a, cfg) -> int:
    text = report_mod.report(Path(a.results))
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"wrote {a.out}")
    else:
        print(text, end="")
    return 0


def cmd_not_built(a, cfg) -> int:
    print(f"'{a.cmd}' is not built yet (needs Kiro CLI headless; see TODO.md).", file=sys.stderr)
    return 2


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="hl-eval", description="Eval tooling for HyperLoop")
    p.add_argument("--config", help=f"path to config (default: ./{config.CONFIG_FILE})")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("collect", help="metrics from one story's .us-ready dir")
    s.add_argument("story_dir", help="path, or a story key under us_ready_root")
    s.add_argument("--out", default="results")
    s.set_defaults(fn=cmd_collect)

    s = sub.add_parser("snapshot", help="checkpoint a story dir at a phase boundary")
    s.add_argument("story_dir", help="path, or a story key under us_ready_root")
    s.add_argument("--phase", required=True, choices=snap.PHASES)
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--task", help="task id; writes to <tasks>/<id>/checkpoints/")
    g.add_argument("--out", help="directory to write the checkpoint into")
    s.add_argument("--tasks", default="tasks")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_snapshot)

    s = sub.add_parser("lint", help="static checks on a context pack")
    s.add_argument("assets_dir")
    s.add_argument("--write-lock", action="store_true", help="pin current skill hashes")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_lint)

    t = sub.add_parser("task", help="golden task dataset").add_subparsers(dest="task_cmd", required=True)
    s = t.add_parser("new", help="scaffold a task folder")
    s.add_argument("id")
    s.add_argument("--story", required=True)
    s.add_argument("--tier", required=True, choices=task_mod.TIERS)
    s.add_argument("--surface", default="backend", choices=task_mod.SURFACES)
    s.add_argument("--repo", action="append", required=True, metavar="NAME@BASE_SHA")
    s.add_argument("--kind", default="capability", choices=task_mod.KINDS)
    s.add_argument("--split", default="dev", choices=task_mod.SPLITS)
    s.add_argument("--rule", action="append", default=[])
    s.add_argument("--tasks", default="tasks")
    s.set_defaults(fn=cmd_task_new)
    s = t.add_parser("validate", help="check every task and the dataset mix")
    s.add_argument("--tasks", default="tasks")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_task_validate)

    s = sub.add_parser("grade", help="score an agent's branch against a task's hidden tests and gold diff")
    s.add_argument("task", help="task id")
    s.add_argument("--repo-dir", required=True, help="git checkout holding the agent's work")
    s.add_argument("--repo", help="repo name in task.yaml (needed when the task has several)")
    s.add_argument("--ref", default="HEAD", help="commit or branch to grade (default HEAD)")
    s.add_argument("--test-cmd", help="overrides test_cmd in task.yaml")
    s.add_argument("--timeout", type=int, default=1800)
    s.add_argument("--trial", type=int, default=1)
    s.add_argument("--story", help="also attach collect output for this story dir or key")
    s.add_argument("--agent-tests", action="store_true",
                   help="also check the agent's own tests: red on base_sha, green on the gold code")
    s.add_argument("--tokens", type=int, help="tokens this run used, read from Kiro (cost)")
    s.add_argument("--minutes", type=float, help="wall-clock minutes of the run (cost)")
    s.add_argument("--pack", help="context pack dir used for the run; its size is recorded as cost")
    s.add_argument("--tasks", default="tasks")
    s.add_argument("--out", default="results", help="results dir; use one per variant, e.g. results/baseline")
    s.set_defaults(fn=cmd_grade)

    s = sub.add_parser("gate-check", help="does the gate catch each diff in a task's injected-bugs/")
    s.add_argument("task", help="task id")
    s.add_argument("--repo-dir", required=True, help="git checkout of the service")
    s.add_argument("--repo", help="repo name in task.yaml (needed when the task has several)")
    s.add_argument("--gate-cmd", help="gate command; default gate_cmd, then test_cmd, from task.yaml")
    s.add_argument("--agent-ref", help="use the test files the agent wrote at this ref instead of hidden tests")
    s.add_argument("--timeout", type=int, default=1800)
    s.add_argument("--tasks", default="tasks")
    s.add_argument("--out", default="results")
    s.set_defaults(fn=cmd_gate_check)

    s = sub.add_parser("restore", help="copy a task checkpoint back into a story dir to re-run one phase")
    s.add_argument("task", help="task id")
    s.add_argument("--phase", required=True, choices=snap.PHASES)
    s.add_argument("--story", required=True, help="story key under us_ready_root, or a path")
    s.add_argument("--force", action="store_true", help="replace a non-empty story dir under us_ready_root")
    s.add_argument("--tasks", default="tasks")
    s.set_defaults(fn=cmd_restore)

    s = sub.add_parser("affected", help="which phases and tasks to re-run for changed pack files")
    s.add_argument("files", nargs="*", help="changed skill or steering files")
    s.add_argument("--git", metavar="REF", help="take the files changed since REF in --pack")
    s.add_argument("--pack", default=".", help="context pack dir (a git checkout) for --git")
    s.add_argument("--tasks", default="tasks")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_affected)

    s = sub.add_parser("compare", help="benefit and cost of a change: two results dirs side by side")
    s.add_argument("before", help="results dir of the baseline")
    s.add_argument("after", help="results dir of the variant")
    s.add_argument("--out")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_compare)

    s = sub.add_parser("report", help="baseline table from collected results")
    s.add_argument("--results", default="results")
    s.add_argument("--out")
    s.set_defaults(fn=cmd_report)

    s = sub.add_parser("run", help="replay a phase with Kiro headless (not built yet)")
    s.set_defaults(fn=cmd_not_built)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.fn(args, config.load(args.config))
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import collect as collect_mod
from . import config, lint as lint_mod, report as report_mod, snapshot as snap, task as task_mod
from . import grade as grade_mod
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
                             test_cmd=a.test_cmd, timeout=a.timeout, trial=a.trial)
    if a.story:
        result["live"] = collect_mod.collect(resolve_story(a.story, cfg), cfg)
    out = Path(a.out) / "graded" / f"{result['task']}__{result['repo']}__t{a.trial}.json"
    write_json(out, result)
    ht, f = result["hidden_tests"], result["files"]
    print(f"wrote {out}")
    print(f"hidden tests: {'not run' if ht['passed'] is None else ('PASS' if ht['passed'] else 'FAIL')}; "
          f"gold files touched: {len(f['gold']) - len(f['missing'])}/{len(f['gold'])}; extra files: {len(f['extra'])}")
    for note in result["notes"]:
        print(f"note: {note}")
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
    print(f"'{a.cmd}' is not built yet (see README: wave 2 and 3).", file=sys.stderr)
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
    s.add_argument("--tasks", default="tasks")
    s.add_argument("--out", default="results")
    s.set_defaults(fn=cmd_grade)

    s = sub.add_parser("report", help="baseline table from collected results")
    s.add_argument("--results", default="results")
    s.add_argument("--out")
    s.set_defaults(fn=cmd_report)

    for name, text in (("gate-check", "wave 2: grade the hard gate on injected bugs"),
                       ("run", "wave 3: replay a phase with Kiro headless")):
        s = sub.add_parser(name, help=text + " (not built yet)")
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

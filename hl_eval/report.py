"""Baseline report over collected live-story results and graded runs."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from .util import read_json


def _rate(values: list) -> str:
    known = [v for v in values if v is not None]
    return f"{sum(1 for v in known if v)}/{len(known)}" if known else "n/a"


def _cell(v) -> str:
    return "-" if v is None else str(v)


def _gates(rows: list[dict]) -> list[str]:
    lines = [f"# Gate checks ({len(rows)})", "", "| Task | Repo | Tests from | Clean code | Caught | Missed |",
             "| --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        missed = ", ".join(b["name"] for b in r["bugs"] if b["applied"] and not b["caught"]) or "-"
        lines.append(f"| {r['task']} | {r['repo']} | {r['tests_from']} | "
                     f"{'pass' if r['clean']['passed'] else 'FAIL'} | {r['caught']}/{r['total']} | {missed} |")
    return lines + [""]


def _graded(rows: list[dict]) -> list[str]:
    lines = [f"# Graded runs ({len(rows)})", "",
             "| Task | Tier | Repo | Trial | Hidden tests | Gold files touched | Extra files | Agent tests | Tokens | Minutes |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        ht, f = r["hidden_tests"], r["files"]
        tests = "not run" if ht["passed"] is None else ("pass" if ht["passed"] else "fail")
        lines.append(f"| {r['task']} | {r.get('tier') or '?'} | {r['repo']} | {r['trial']} | {tests} | "
                     f"{len(f['gold']) - len(f['missing'])}/{len(f['gold'])} | {len(f['extra'])} | "
                     f"{(r.get('agent_tests') or {}).get('verdict', '-')} | "
                     f"{_cell((r.get('cost') or {}).get('tokens'))} | {_cell((r.get('cost') or {}).get('minutes'))} |")
    by_task: dict[str, list] = {}
    for r in rows:
        by_task.setdefault(r["task"], []).append(r["hidden_tests"]["passed"])
    ran = {t: v for t, v in by_task.items() if all(x is not None for x in v)}
    lines += ["", f"- Tasks passing hidden tests at least once: {sum(any(v) for v in ran.values())}/{len(ran)}",
              f"- Tasks passing hidden tests every trial: {sum(all(v) for v in ran.values())}/{len(ran)}", ""]
    return lines


def report(results_dir: Path) -> str:
    docs = [r for r in (read_json(p) for p in sorted(Path(results_dir).rglob("*.json"))) if isinstance(r, dict)]
    graded = [r for r in docs if r.get("kind") == "graded_run"]
    rows = [r for r in docs if r.get("kind") == "live_story"]
    gates = [r for r in docs if r.get("kind") == "gate_check"]
    if not rows and not graded and not gates:
        return f"No live_story or graded_run results under {results_dir}\n"
    head = (_graded(graded) if graded else []) + (_gates(gates) if gates else [])
    if not rows:
        return "\n".join(head)
    return "\n".join(head) + ("\n" if head else "") + _live(rows)


def _live(rows: list[dict]) -> str:
    lines = [f"# HyperLoop baseline ({len(rows)} stories)", "",
             "| Story | Tier | Verdict | Attempts | First pass | must_fix | Degraded | Skills missing |",
             "| --- | --- | --- | --- | --- | --- | --- | --- |"]

    def cell(v):
        return "?" if v is None else str(v)

    by_rule: Counter = Counter()
    for r in rows:
        g, rv, sk = r["gate"], r["review"], r["skills"]
        by_rule.update(rv.get("by_rule") or {})
        miss = sk.get("missing")
        lines.append(f"| {r['story']} | {cell(r.get('tier'))} | {cell(g.get('verdict'))} | {cell(g.get('attempts'))} | "
                     f"{cell(g.get('first_pass'))} | {cell(rv.get('must_fix'))} | {cell(r.get('degraded'))} | "
                     f"{'?' if miss is None else (', '.join(miss) or '-')} |")
    attempts = [r["gate"]["attempts"] for r in rows if isinstance(r["gate"].get("attempts"), int)]
    lines += ["", "## Totals", "",
              f"- First-pass rate: {_rate([r['gate'].get('first_pass') for r in rows])}",
              f"- Mean gate attempts: {sum(attempts) / len(attempts):.2f}" if attempts else "- Mean gate attempts: n/a",
              f"- Degraded runs: {_rate([r.get('degraded') for r in rows])}",
              f"- Stories with a required skill not loaded: {_rate([bool(r['skills']['missing']) if r['skills'].get('missing') is not None else None for r in rows])}"]
    if by_rule:
        lines += ["", "## must_fix by rule", ""] + [f"- {rule}: {n}" for rule, n in by_rule.most_common()]
    gaps = Counter(s for r in rows for s in r.get("missing_sources", []))
    if gaps:
        lines += ["", "## Sources not found (check hl-eval.config.json)", ""] + [f"- {s}: {n} stories" for s, n in gaps.most_common()]
    return "\n".join(lines) + "\n"

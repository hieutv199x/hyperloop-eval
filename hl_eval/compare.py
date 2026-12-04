"""Compare two result sets: what a change bought, and what it cost.

Benefit comes from graded runs and gate checks. Cost comes from what was
recorded with each graded run (tokens, minutes, gate attempts, diff size) and
the size of the context pack. A change is only worth keeping when the two are
read together. Without tokens or minutes on both sides the cost direction is
"unknown": diff size and pack size alone do not say what a run cost.
"""
from __future__ import annotations

from pathlib import Path

from .util import read_json

COST_FIELDS = (("tokens", "Tokens per run"), ("minutes", "Minutes per run"),
               ("gate_attempts", "Gate attempts per run"), ("diff_lines", "Lines changed per run"),
               ("pack_chars", "Context pack size (chars)"))
THRESHOLD_PCT = 5.0


def _load(results_dir: Path) -> tuple[dict, dict]:
    graded: dict[tuple, list] = {}
    gates: dict[tuple, dict] = {}
    for p in sorted(Path(results_dir).rglob("*.json")):
        r = read_json(p)
        if not isinstance(r, dict):
            continue
        key = (r.get("task"), r.get("repo"))
        if r.get("kind") == "graded_run":
            graded.setdefault(key, []).append(r)
        elif r.get("kind") == "gate_check":
            gates[key] = r
    return graded, gates


def _mean(values: list) -> float | None:
    known = [float(v) for v in values if v is not None]
    return sum(known) / len(known) if known else None


def _task_stats(runs: list[dict]) -> dict:
    return {
        "trials": len(runs),
        "hidden": _mean([r["hidden_tests"]["passed"] for r in runs]),
        "agent": _mean([(r["agent_tests"]["verdict"] == "ok") for r in runs
                        if r.get("agent_tests") and r["agent_tests"]["verdict"] not in ("none", "not-run")]),
        "extra": _mean([len(r["files"]["extra"]) for r in runs]),
    }


def _frac(v: float | None) -> str:
    return "n/a" if v is None else f"{v:.0%}"


def _num(v: float | None) -> str:
    if v is None:
        return "n/a"
    return f"{v:,.0f}" if abs(v) >= 100 else f"{v:,.1f}"


def _direction(b: dict, a: dict) -> str:
    for field in ("hidden", "agent"):
        x, y = b[field], a[field]
        if x is not None and y is not None and x != y:
            return "improved" if y > x else "regressed"
    return "same"


def compare(before_dir: Path, after_dir: Path) -> dict:
    bg, bgate = _load(before_dir)
    ag, agate = _load(after_dir)

    tasks = []
    for key in sorted(set(bg) & set(ag), key=str):
        b, a = _task_stats(bg[key]), _task_stats(ag[key])
        tasks.append({"task": key[0], "repo": key[1], "before": b, "after": a, "change": _direction(b, a)})

    gates = []
    for key in sorted(set(bgate) & set(agate), key=str):
        b, a = bgate[key], agate[key]
        change = "same"
        if b["total"] and a["total"]:
            rb, ra = b["caught"] / b["total"], a["caught"] / a["total"]
            change = "improved" if ra > rb else ("regressed" if ra < rb else "same")
        gates.append({"task": key[0], "repo": key[1], "before": f"{b['caught']}/{b['total']}",
                      "after": f"{a['caught']}/{a['total']}", "change": change})

    shared = set(bg) & set(ag)
    costs = []
    for field, label in COST_FIELDS:
        bv = _mean([(r.get("cost") or {}).get(field) for k in shared for r in bg[k]])
        av = _mean([(r.get("cost") or {}).get(field) for k in shared for r in ag[k]])
        pct = None if bv in (None, 0) or av is None else (av - bv) / bv * 100
        costs.append({"field": field, "label": label, "before": bv, "after": av, "pct": pct})

    counts = {c: sum(1 for t in tasks + gates if t["change"] == c) for c in ("improved", "regressed", "same")}
    pcts = [c["pct"] for c in costs if c["pct"] is not None]
    run_cost_known = any(c["pct"] is not None for c in costs if c["field"] in ("tokens", "minutes"))
    if not pcts or not run_cost_known:
        cost_dir = "unknown"
    elif max(pcts) > THRESHOLD_PCT and min(pcts) < -THRESHOLD_PCT:
        cost_dir = "mixed"
    elif max(pcts) > THRESHOLD_PCT:
        cost_dir = "up"
    elif min(pcts) < -THRESHOLD_PCT:
        cost_dir = "down"
    else:
        cost_dir = "flat"

    return {"schema": 1, "kind": "comparison", "before": str(before_dir), "after": str(after_dir),
            "tasks": tasks, "gates": gates, "costs": costs, "counts": counts, "cost_direction": cost_dir,
            "only_before": sorted(str(k[0]) for k in (set(bg) | set(bgate)) - (set(ag) | set(agate))),
            "only_after": sorted(str(k[0]) for k in (set(ag) | set(agate)) - (set(bg) | set(bgate))),
            "reading": _reading(counts, cost_dir, tasks, gates)}


def _reading(counts: dict, cost_dir: str, tasks: list, gates: list) -> list[str]:
    up, down = counts["improved"], counts["regressed"]
    if not tasks and not gates:
        return ["Nothing to compare: the two result sets share no task."]
    if up and down:
        line = f"Mixed: {up} improved, {down} regressed. Look at the regressed tasks before keeping the change."
    elif down:
        line = f"Worse: {down} regressed, none improved. Do not keep the change."
    elif up:
        line = {"down": f"Net gain: {up} improved and cost went down.",
                "flat": f"Net gain: {up} improved at about the same cost.",
                "up": f"Gain at a cost: {up} improved, but cost went up. Keep it only if the gain is worth the extra cost.",
                "mixed": f"Gain with mixed cost: {up} improved; some costs rose and some fell.",
                "unknown": f"{up} improved; cost was not recorded, so the trade-off is unknown."}[cost_dir]
    else:
        line = {"down": "Same results, cheaper. Keep the change.",
                "up": "Same results, more expensive. Do not keep the change.",
                "flat": "No measurable difference in results or cost.",
                "mixed": "Same results; some costs rose and some fell.",
                "unknown": "Same results; cost was not recorded."}[cost_dir]
    out = [line]
    trials = [t["before"]["trials"] for t in tasks] + [t["after"]["trials"] for t in tasks]
    if len(tasks) + len(gates) < 5 or (trials and max(trials) == 1):
        out.append("Small sample (few tasks or one trial each): treat this as a hint, not a result.")
    if cost_dir == "unknown":
        out.append("Record cost when grading: --tokens, --minutes, --pack.")
    return out


def render(c: dict) -> str:
    lines = [f"# Compare: {c['before']} -> {c['after']}", ""]
    lines += [f"- {text}" for text in c["reading"]] + [""]
    if c["tasks"]:
        lines += ["## Benefit: graded runs", "",
                  "| Task | Repo | Hidden tests pass | Agent tests ok | Extra files | Change |",
                  "| --- | --- | --- | --- | --- | --- |"]
        for t in c["tasks"]:
            b, a = t["before"], t["after"]
            lines.append(f"| {t['task']} | {t['repo']} | {_frac(b['hidden'])} -> {_frac(a['hidden'])} | "
                         f"{_frac(b['agent'])} -> {_frac(a['agent'])} | {_num(b['extra'])} -> {_num(a['extra'])} | "
                         f"{t['change']} |")
        lines.append("")
    if c["gates"]:
        lines += ["## Benefit: injected bugs caught", "", "| Task | Repo | Before | After | Change |",
                  "| --- | --- | --- | --- | --- |"]
        lines += [f"| {g['task']} | {g['repo']} | {g['before']} | {g['after']} | {g['change']} |" for g in c["gates"]]
        lines.append("")
    lines += ["## Cost (mean over the tasks in both sets)", "", "| Measure | Before | After | Change |",
              "| --- | --- | --- | --- |"]
    for k in c["costs"]:
        pct = "n/a" if k["pct"] is None else f"{k['pct']:+.0f}%"
        lines.append(f"| {k['label']} | {_num(k['before'])} | {_num(k['after'])} | {pct} |")
    lines.append("")
    n = c["counts"]
    lines.append(f"Improved {n['improved']}, regressed {n['regressed']}, same {n['same']}. Cost: {c['cost_direction']}.")
    for label, names in (("Only in before", c["only_before"]), ("Only in after", c["only_after"])):
        if names:
            lines.append(f"{label}: {', '.join(names)}")
    return "\n".join(lines) + "\n"

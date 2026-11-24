"""Portable QualityFabric analytics engine: ingest REAL test evidence, track quality across repos.

No synthetic data is silently inserted. Scope is a local QA dashboard, not a public SaaS.
"""
from __future__ import annotations

import csv
import io
import json
import os
import sqlite3
import uuid
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_DB = Path(os.environ.get("QUALITY_HUB_DB", "reports/quality-hub.sqlite3"))
MAX_EVIDENCE_BYTES = 25 * 1024 * 1024


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_limited(path: Path) -> bytes:
    with path.open("rb") as handle:
        content = handle.read(MAX_EVIDENCE_BYTES + 1)
    if len(content) > MAX_EVIDENCE_BYTES:
        raise ValueError(f"Evidence exceeds 25 MiB limit: {path}")
    return content


def parse_junit(path: Path) -> list[dict[str, Any]]:
    root = ET.fromstring(read_limited(path))
    if root.tag not in ("testsuite", "testsuites"):
        raise ValueError("Not a JUnit XML document")
    cases = []
    for item in root.iter("testcase"):
        status = "passed"
        message = ""
        for tag, state in (("error", "error"), ("failure", "failed"), ("skipped", "skipped")):
            child = item.find(tag)
            if child is not None:
                status = state
                message = (child.attrib.get("message") or child.text or "")[:300]
                break
        classname = item.get("classname", "unknown")
        cases.append({"suite": classname, "name": item.get("name", "unnamed"),
                      "status": status, "seconds": float(item.get("time") or 0),
                      "flaky": False, "message": message})
    return cases


def parse_playwright_json(path: Path) -> list[dict[str, Any]]:
    data = json.loads(read_limited(path))
    cases: list[dict[str, Any]] = []

    def traverse(suite: dict[str, Any], parents: list[str]) -> None:
        titles = parents + ([suite["title"]] if suite.get("title") else [])
        for spec in suite.get("specs", []):
            for test in spec.get("tests", []):
                results = test.get("results", [])
                statuses = [r.get("status") for r in results]
                final = statuses[-1] if statuses else test.get("status", "skipped")
                status = {"timedOut": "failed", "interrupted": "error", "passed": "passed",
                          "failed": "failed", "skipped": "skipped"}.get(final, "error")
                # Playwright can mark an expected failure as expected. Do not count it as a regression.
                if test.get("expectedStatus") == "failed" and status == "failed":
                    status = "passed"
                flaky = status == "passed" and any(s in ("failed", "timedOut") for s in statuses[:-1])
                seconds = sum(float(r.get("duration", 0)) for r in results) / 1000
                cases.append({"suite": " / ".join(titles) or "playwright",
                              "name": f"{spec.get('title', 'unknown')} [{test.get('projectName', 'default')}]",
                              "status": status, "seconds": seconds, "flaky": flaky,
                              "message": ""})
        for child in suite.get("suites", []):
            traverse(child, titles)

    for suite in data.get("suites", []):
        traverse(suite, [])
    return cases


def parse_coverage(path: Path) -> float:
    root = ET.fromstring(read_limited(path))
    if root.tag != "coverage":
        raise ValueError("Expected Cobertura coverage.xml")
    if root.get("lines-covered") and root.get("lines-valid"):
        valid = int(root.attrib["lines-valid"])
        return round(100 * int(root.attrib["lines-covered"]) / valid, 2) if valid else 0.0
    return round(float(root.attrib["line-rate"]) * 100, 2)


def parse_k6(path: Path) -> dict[str, Any]:
    data = json.loads(read_limited(path))
    metrics = data.get("metrics", {})
    duration = metrics.get("http_req_duration", {}).get("values", {})
    req_failed = metrics.get("http_req_failed", {}).get("values", {})
    violated = []
    for name, definition in metrics.items():
        for expression, outcome in definition.get("thresholds", {}).items():
            if outcome.get("ok") is False:
                violated.append(f"{name}: {expression}")
    return {"p95_ms": round(float(duration["p(95)"]), 2) if "p(95)" in duration else None,
            "http_error_rate_pct": round(float(req_failed["rate"]) * 100, 2)
            if "rate" in req_failed else None,
            "performance_pass": not bool(violated) if any(v.get("thresholds") for v in metrics.values()) else None,
            "performance_breaches": violated}


def parse_defects(path: Path) -> list[dict[str, str]]:
    raw = json.loads(read_limited(path))
    items = raw if isinstance(raw, list) else [raw]
    out = []
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Defect JSON entries must be objects")
        out.append({"id": str(item.get("id") or item.get("key") or "UNTRACKED")[:80],
                    "title": str(item.get("title") or item.get("summary") or "Untitled")[:180],
                    "severity": str(item.get("severity") or "unspecified")[:30].lower(),
                    "status": str(item.get("status") or "untriaged")[:30].lower()})
    return out


def create_db(path: Path = DEFAULT_DB) -> sqlite3.Connection:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(path))
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    con.executescript("""
    CREATE TABLE IF NOT EXISTS runs (
      id TEXT PRIMARY KEY, project TEXT NOT NULL, build_id TEXT NOT NULL,
      branch TEXT NOT NULL, environment TEXT NOT NULL, recorded_at TEXT NOT NULL,
      origin TEXT NOT NULL CHECK(origin IN ('real', 'synthetic')),
      status TEXT NOT NULL, tests INTEGER NOT NULL, passed INTEGER NOT NULL,
      failed INTEGER NOT NULL, errors INTEGER NOT NULL, skipped INTEGER NOT NULL,
      duration_seconds REAL NOT NULL, coverage_pct REAL, p95_ms REAL,
      http_error_rate_pct REAL, performance_pass INTEGER,
      gate_status TEXT NOT NULL, gate_reasons TEXT NOT NULL, sources_json TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS cases (
      run_id TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
      suite TEXT NOT NULL, name TEXT NOT NULL, status TEXT NOT NULL,
      seconds REAL NOT NULL, flaky INTEGER NOT NULL, message TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_runs_project_date ON runs(project, recorded_at DESC);
    CREATE INDEX IF NOT EXISTS idx_cases_run ON cases(run_id);
    CREATE TABLE IF NOT EXISTS defects (
      run_id TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
      defect_id TEXT NOT NULL, title TEXT NOT NULL, severity TEXT NOT NULL, status TEXT NOT NULL
    );
    """)
    return con


def ingest(*, project: str, build_id: str, junit: list[Path] | None = None,
           playwright: list[Path] | None = None, coverage: Path | None = None,
           k6: Path | None = None, defects: Path | None = None, db_path: Path = DEFAULT_DB,
           run_id: str | None = None, branch: str = "local", environment: str = "local",
           origin: str = "real", min_tests: int = 1, min_coverage: float | None = None,
           max_p95_ms: float | None = None) -> dict[str, Any]:
    if not project.strip() or not build_id.strip():
        raise ValueError("Nonempty project and build_id required")
    if origin not in ("real", "synthetic"):
        raise ValueError("origin must be real or synthetic")
    inputs = [("junit", p) for p in (junit or [])] + [("playwright", p) for p in (playwright or [])]
    if not inputs:
        raise ValueError("At least one JUnit or Playwright report is required. No invented test runs.")
    cases: list[dict[str, Any]] = []
    for kind, path in inputs:
        cases.extend(parse_junit(path) if kind == "junit" else parse_playwright_json(path))
    if not cases:
        raise ValueError("Reports contain zero test cases; refusing to ingest an empty run")
    counts = Counter(c["status"] for c in cases)
    stats: dict[str, Any] = {"tests": len(cases), "passed": counts["passed"],
            "failed": counts["failed"], "errors": counts["error"],
            "skipped": counts["skipped"], "duration_seconds": round(sum(c["seconds"] for c in cases), 3),
            "coverage_pct": parse_coverage(coverage) if coverage else None,
            "p95_ms": None, "http_error_rate_pct": None, "performance_pass": None}
    perf = parse_k6(k6) if k6 else {}
    for metric in ("p95_ms", "http_error_rate_pct", "performance_pass"):
        stats[metric] = perf.get(metric)
    reasons = []
    if stats["tests"] - stats["skipped"] < min_tests:
        reasons.append(f"Executed tests below min_tests={min_tests}")
    if stats["failed"] + stats["errors"]:
        reasons.append("Test failures/errors present")
    if min_coverage is not None:
        if stats["coverage_pct"] is None:
            reasons.append("Coverage evidence missing")
        elif stats["coverage_pct"] < min_coverage:
            reasons.append(f"Coverage below {min_coverage}%")
    if max_p95_ms is not None:
        if stats["p95_ms"] is None:
            reasons.append("k6 p95 evidence missing")
        elif stats["p95_ms"] > max_p95_ms:
            reasons.append(f"p95 above {max_p95_ms}ms")
    if stats["performance_pass"] is False:
        reasons.append("k6 thresholds breached: " + ", ".join(perf["performance_breaches"]))
    stats["status"] = "failed" if stats["failed"] + stats["errors"] else "passed"
    stats["gate_status"] = "blocked" if reasons else "passed"
    stats["gate_reasons"] = reasons
    stats.update({"id": run_id or str(uuid.uuid4()), "project": project.strip(), "build_id": build_id.strip(),
                  "branch": branch, "environment": environment, "recorded_at": utcnow(), "origin": origin,
                  "sources": [str(p) for _, p in inputs] +
                  [str(p) for p in (coverage, k6, defects) if p is not None]})
    defect_rows = parse_defects(defects) if defects else []
    con = create_db(db_path)
    try:
        with con:
            con.execute("DELETE FROM runs WHERE id=?", (stats["id"],))
            con.execute("""INSERT INTO runs VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (stats["id"], stats["project"], stats["build_id"], stats["branch"], stats["environment"],
                 stats["recorded_at"], stats["origin"], stats["status"], stats["tests"], stats["passed"],
                 stats["failed"], stats["errors"], stats["skipped"], stats["duration_seconds"],
                 stats["coverage_pct"], stats["p95_ms"], stats["http_error_rate_pct"],
                 None if stats["performance_pass"] is None else int(stats["performance_pass"]),
                 stats["gate_status"], json.dumps(stats["gate_reasons"]), json.dumps(stats["sources"])))
            con.executemany("INSERT INTO cases VALUES (?,?,?,?,?,?,?)",
                [(stats["id"], c["suite"], c["name"], c["status"], c["seconds"], int(c["flaky"]), c["message"])
                 for c in cases])
            con.executemany("INSERT INTO defects VALUES (?,?,?,?,?)",
                [(stats["id"], d["id"], d["title"], d["severity"], d["status"]) for d in defect_rows])
    finally:
        con.close()
    return stats


def overview(db_path: Path = DEFAULT_DB, project: str | None = None, limit: int = 20,
             include_synthetic: bool = False) -> dict[str, Any]:
    con = create_db(db_path)
    try:
        origin_filter = "" if include_synthetic else " WHERE origin='real'"
        projects = [row["project"] for row in con.execute(
            f"SELECT DISTINCT project FROM runs{origin_filter} ORDER BY project")]
        where = "WHERE 1=1"
        params: list[Any] = []
        if not include_synthetic:
            where += " AND origin='real'"
        if project and project != "all":
            where += " AND project=?"
            params.append(project)
        rows = con.execute(f"SELECT * FROM runs {where} ORDER BY recorded_at DESC, rowid DESC LIMIT ?",
                           (*params, min(max(limit, 1), 100))).fetchall()
        runs = []
        for r in rows:
            rec = dict(r)
            rec["gate_reasons"] = json.loads(rec["gate_reasons"])
            rec["sources"] = json.loads(rec.pop("sources_json"))
            rec["performance_pass"] = (bool(rec["performance_pass"])
                                       if rec["performance_pass"] is not None else None)
            runs.append(rec)
        current = runs[0] if runs else None
        suites = []
        recent_failures = []
        defects = []
        if current:
            for row in con.execute("""SELECT suite, status, count(*) AS n FROM cases
                                     WHERE run_id=? GROUP BY suite,status""", (current["id"],)):
                suites.append(dict(row))
            recent_failures = [dict(row) for row in con.execute("""SELECT suite,name,status,message,seconds
                        FROM cases WHERE run_id=? AND status IN ('failed','error') ORDER BY seconds DESC LIMIT 20""",
                        (current["id"],))]
            defects = [dict(row) for row in con.execute("""SELECT defect_id,title,severity,status FROM defects
                             WHERE run_id=? ORDER BY severity""", (current["id"],))]
        # Repeatability across independently ingested builds: transition is a candidate, not proven flakiness.
        history = defaultdict(set)
        for run in runs:
            for row in con.execute("SELECT suite,name,status FROM cases WHERE run_id=?", (run["id"],)):
                history[(run["project"], row["suite"], row["name"])].add(row["status"])
        inconsistent = sum(1 for statuses in history.values() if "passed" in statuses and
                           ("failed" in statuses or "error" in statuses))
        return {"generated_at": utcnow(), "project": project or "all", "projects": projects,
                "current": current, "runs": runs, "trend": list(reversed(runs)),
                "suites": suites, "recent_failures": recent_failures,
                "defects": defects, "inconsistent_test_candidates": inconsistent,
                "current_flaky_retries": (con.execute("SELECT COUNT(*) FROM cases WHERE run_id=? AND flaky=1",
                                                      (current["id"],)).fetchone()[0] if current else None),
                "provenance": "real evidence" if not include_synthetic else "real + explicitly synthetic"}
    finally:
        con.close()


def export_runs_csv(db_path: Path = DEFAULT_DB, project: str | None = None) -> str:
    con = create_db(db_path)
    try:
        where = "WHERE origin='real'"
        params = ()
        if project and project != "all":
            where += " AND project=?"
            params = (project,)
        data = con.execute(f"SELECT * FROM runs {where} ORDER BY recorded_at DESC, rowid DESC",
                           params).fetchall()
    finally:
        con.close()
    output = io.StringIO()
    columns = ["id", "project", "build_id", "branch", "environment", "recorded_at", "status", "tests",
               "passed", "failed", "errors", "skipped", "coverage_pct", "p95_ms", "gate_status"]
    writer = csv.DictWriter(output, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for row in data:
        values = dict(row)
        for column in ("id", "project", "build_id", "branch", "environment"):
            if values[column].lstrip().startswith(("=", "+", "@", "-")):
                values[column] = "'" + values[column]
        writer.writerow(values)
    return output.getvalue()

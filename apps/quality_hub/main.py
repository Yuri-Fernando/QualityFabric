"""Read-only, localhost-first web dashboard for evidence-backed QA metrics."""
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, PlainTextResponse
from qualityfabric.analytics import DEFAULT_DB, export_runs_csv, overview

def active_db() -> Path:
    return Path(os.getenv("QUALITY_HUB_DB", str(DEFAULT_DB)))

STATIC = Path(__file__).parent / "static"
app = FastAPI(title="QualityFabric Quality Hub", version="2.0.0",
              description="Read-only QA analytics. Run the server bound to 127.0.0.1 unless authenticated upstream.")

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC / "index.html")

@app.get("/hub.css", include_in_schema=False)
def css():
    return FileResponse(STATIC / "hub.css", media_type="text/css")

@app.get("/hub.js", include_in_schema=False)
def javascript():
    return FileResponse(STATIC / "hub.js", media_type="application/javascript")

@app.get("/api/analytics/health")
def health():
    return {"status": "ok", "service": "qualityfabric-hub", "database_exists": active_db().exists()}

@app.get("/api/analytics/overview")
def dashboard(project: str | None = Query(None, max_length=100), limit: int = Query(20, ge=1, le=100)):
    return overview(db_path=active_db(), project=project, limit=limit)

@app.get("/api/analytics/runs/{run_id}")
def run_details(run_id: str):
    from qualityfabric.analytics import create_db
    con = create_db(active_db())
    try:
        run = con.execute("SELECT id,project,build_id,origin,status FROM runs WHERE id=?", (run_id,)).fetchone()
        if run is None or run["origin"] != "real":
            raise HTTPException(404, detail="Run not found")
        return {"run": dict(run), "cases": [dict(r) for r in con.execute(
            "SELECT suite,name,status,seconds,flaky,message FROM cases WHERE run_id=? ORDER BY suite,name", (run_id,))]}
    finally:
        con.close()

@app.get("/api/analytics/export.csv", response_class=PlainTextResponse)
def export(project: str | None = Query(None, max_length=100)):
    return PlainTextResponse(export_runs_csv(active_db(), project), media_type="text/csv", headers={
        "Content-Disposition": 'attachment; filename="qualityfabric-runs.csv"'})

@app.get("/metrics", response_class=PlainTextResponse)
def prometheus():
    """Optional Prometheus scrape target; only exposes latest local QA run metrics."""
    current = overview(db_path=active_db(), limit=1)["current"]
    if not current:
        return PlainTextResponse("# No real QA evidence ingested yet\n")
    labels = 'project="' + current["project"].replace('\\','').replace('"','') + '"'
    samples = {
        "qualityfabric_tests_total": current["tests"],
        "qualityfabric_tests_failed": current["failed"] + current["errors"],
        "qualityfabric_tests_passed": current["passed"],
        "qualityfabric_quality_gate_pass": int(current["gate_status"] == "passed"),
    }
    if current["coverage_pct"] is not None:
        samples["qualityfabric_coverage_percent"] = current["coverage_pct"]
    if current["p95_ms"] is not None:
        samples["qualityfabric_k6_p95_ms"] = current["p95_ms"]
    return PlainTextResponse("\n".join(f"# TYPE {name} gauge\n{name}{{{labels}}} {value}"
                                        for name, value in samples.items()) + "\n")

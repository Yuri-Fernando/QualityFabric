"""Build a self-contained offline HTML snapshot using only REAL stored test evidence.
It does not run tests or simulate runs, and its banner says it is not live.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from qualityfabric.analytics import DEFAULT_DB, create_db, overview
STATIC = ROOT / 'apps/quality_hub/static'


def make_snapshot(db: Path = DEFAULT_DB, target: Path = ROOT / 'reports/QualityFabric-Dashboard.html'):
    data = overview(db_path=db, limit=100)
    details = {}
    con = create_db(db)
    try:
        for run in data['runs']:
            rows = [dict(r) for r in con.execute('SELECT suite,name,status,seconds,flaky,message FROM cases WHERE run_id=?', (run['id'],))]
            defects = [dict(row) for row in con.execute(
                'SELECT defect_id,title,severity,status FROM defects WHERE run_id=? ORDER BY severity',
                (run['id'],))]
            details[run['id']] = {'run': run, 'cases': rows, 'defects': defects}
    finally:
        con.close()
    payload = json.dumps({'overview': data, 'details': details}, ensure_ascii=False).replace('<','\\u003c').replace('&','\\u0026').replace('\u2028','\\u2028')
    html = (STATIC / 'index.html').read_text(encoding='utf-8')
    html = html.replace('<link rel="stylesheet" href="/hub.css">', '<style>' + (STATIC / 'hub.css').read_text(encoding='utf-8') + '</style>')
    html = html.replace('<script src="/hub.js" defer></script>',
                        '<script>window.QF_OFFLINE = ' + payload + ';</script><script>' + (STATIC / 'hub.js').read_text(encoding='utf-8') + '</script>')
    html = html.replace('<div class="breadcrumbs">WORKSPACE', '<div class="breadcrumbs">OFFLINE SNAPSHOT / WORKSPACE')
    html = html.replace('LOCAL REPORTING ONLY', 'OFFLINE REPORT / STATIC SNAPSHOT — NOT LIVE')
    html = html.replace('QUALITY OBSERVABILITY / LIVE EVIDENCE', 'QUALITY OBSERVABILITY / SNAPSHOT')
    html = html.replace('LOCAL ENVIRONMENT', 'OFFLINE SNAPSHOT')
    html = html.replace('Local observability', 'Snapshot de evidências')
    html = '\n'.join(line for line in html.split('\n') if 'href="/docs"' not in line)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding='utf-8')
    return target


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--db', type=Path, default=DEFAULT_DB)
    ap.add_argument('--out', type=Path, default=ROOT / 'reports/QualityFabric-Dashboard.html')
    args = ap.parse_args()
    print(make_snapshot(args.db, args.out))

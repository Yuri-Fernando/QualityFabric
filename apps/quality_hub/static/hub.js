/* Read-only dashboard. All untrusted data enter via textContent, never innerHTML. */
const $ = id => document.getElementById(id);
const fmt = (v, suffix = '') => v === null || v === undefined ? '—' : `${v}${suffix}`;
const percent = (n, d) => d > 0 ? (100 * n / d) : null;
const one = x => x === null ? '—' : `${Number(x).toFixed(1)}%`;
const datetime = value => { try { return new Date(value).toLocaleString('pt-BR', {dateStyle:'short',timeStyle:'short'}); } catch { return '—'; } };
const node = (tag, text, className) => { const n = document.createElement(tag); if(text !== undefined) n.textContent = String(text); if(className) n.className = className; return n; };
function set(id, value) { $(id).textContent = String(value); }
function badge(text, klass) { return node('span', text, `status-pill ${klass}`); }
function chart(trend) {
  const root = $('chart-trend'); root.replaceChildren();
  if (!trend.length) { root.append(node('p','Nenhuma execução registrada.','empty')); return; }
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns,'svg'); svg.setAttribute('viewBox','0 0 640 210'); svg.setAttribute('role','img');
  svg.setAttribute('aria-label',`Taxa de aprovação de ${trend.length} execuções reais`);
  const add = (tag, attrs, text) => { const el = document.createElementNS(ns,tag); for(const [key,val] of Object.entries(attrs))el.setAttribute(key,String(val)); if(text!==undefined)el.textContent=String(text);svg.append(el);return el; };
  const left=42,right=618,top=13,bottom=177, y=v=>bottom-(v/100)*(bottom-top);
  for(let t=0;t<=100;t+=25){add('line',{x1:left,y1:y(t),x2:right,y2:y(t),stroke:'#24404d','stroke-dasharray':'4 5'}); add('text',{x:26,y:y(t)+4,fill:'#648698','font-size':'12','text-anchor':'end'},`${t}`);}
  const vals=trend.map(r=>percent(r.passed,r.tests-r.skipped));
  const x=i=>trend.length===1? (left+right)/2:left+i*(right-left)/(trend.length-1);
  const coords=vals.map((v,i)=>[x(i),y(v??0)]);
  const poly=coords.map(p=>p.join(',')).join(' ');
  if(coords.length>1 && vals.every(v=>v!==null)){const area=`${left},${bottom} ${poly} ${right},${bottom}`; add('polygon',{points:area,fill:'#4fd2a2','fill-opacity':'.09'});add('polyline',{points:poly,fill:'none',stroke:'#58e0b1','stroke-width':'3','stroke-linejoin':'round','stroke-linecap':'round'});}
  coords.forEach((p,i)=>{if (vals[i]===null) return; const c=add('circle',{cx:p[0],cy:p[1],r:'4.2',fill:vals[i]===100?'#67e9b7':'#f3af8c',stroke:'#0f2631','stroke-width':'2'});c.appendChild(document.createElementNS(ns,'title')).textContent=`${trend[i].build_id}: ${one(vals[i])}`;});
  const show=[0,Math.floor((trend.length-1)/2),trend.length-1].filter((v,i,a)=>a.indexOf(v)===i);
  for(const idx of show){const r=trend[idx];add('text',{x:x(idx),y:199,fill:'#66889a','font-size':'11','text-anchor':'middle'},String(r.build_id).slice(0,13));}
  root.append(svg);
}
function suites(rows){
  const root=$('suite-bars');root.replaceChildren();if(!rows.length){root.append(node('p','Nenhuma suíte importada.','empty'));return;}
  const groups=new Map();for(const entry of rows){const group=groups.get(entry.suite)||{passed:0,failed:0,skipped:0,error:0};group[entry.status]=(group[entry.status]||0)+entry.n;groups.set(entry.suite,group);}
  const top=[...groups.entries()].sort((a,b)=>Object.values(b[1]).reduce((x,y)=>x+y,0)-Object.values(a[1]).reduce((x,y)=>x+y,0)).slice(0,6);
  for(const [name,g] of top){const total=Object.values(g).reduce((a,b)=>a+b,0),block=node('div',undefined,'suite-block');const head=node('div',undefined,'suite-head');head.append(node('span',name),node('strong',`${g.passed||0} / ${total} aprovados`));block.append(head);const track=node('div',undefined,'suite-track');for(const type of ['passed','failed','error','skipped']){const bar=node('span',undefined,type==='error'?'failed':type);bar.style.width=`${100*(g[type]||0)/total}%`;bar.title=`${type}: ${g[type]||0}`;track.append(bar);}block.append(track);root.append(block);}
}
function failures(data){const root=$('failure-items');root.replaceChildren();if(!data.length){root.append(node('p','Nenhuma falha registrada no último build.','empty'));return;}for(const f of data.slice(0,5)){const row=node('div',undefined,'failure-entry');row.append(node('div',`${f.suite} / ${f.name}`,'failure-title'),node('div',f.message || `${f.status} em ${f.seconds.toFixed(2)} segundos`,'failure-detail'));root.append(row);}}
function runHistory(data){const root=$('history-rows');root.replaceChildren();if(!data.length){const row=node('tr');const cell=node('td','Nenhum build importado.','empty');cell.colSpan=5;row.append(cell);root.append(row);return;}
 for(const r of data){const tr=node('tr');const build=node('td');const btn=node('button',r.build_id,'table-button');btn.type='button';btn.addEventListener('click',()=>loadDetails(r.id));build.append(btn,node('span',r.project,'build-sub'));tr.append(build,node('td',r.tests));tr.append(node('td',one(percent(r.passed,r.tests-r.skipped))));const cell=node('td');cell.append(badge(r.gate_status==='passed'?'PASS':'BLOCKED',r.gate_status==='passed'?'passed':'blocked'));tr.append(cell,node('td',datetime(r.recorded_at)));root.append(tr);}
}
async function loadDetails(id){let data;if(window.QF_OFFLINE){data=window.QF_OFFLINE.details?.[id];if(!data)return;}else{const response=await fetch(`/api/analytics/runs/${encodeURIComponent(id)}`);if(!response.ok)return;data=await response.json();}set('detail-title',`Build ${data.run.build_id} — ${data.run.project}`);const tbody=$('dialog-cases');tbody.replaceChildren();for(const c of data.cases){const tr=node('tr');tr.append(node('td',`${c.suite} / ${c.name}`));const status=node('td');status.append(badge(c.flaky?'flaky → passed':c.status,c.status==='passed'?'passed':'blocked'));tr.append(status,node('td',`${Number(c.seconds).toFixed(3)}s`));tbody.append(tr);} $('detail-dialog').showModal();}
function display(data){const cur=data.current;const select=$('project-select'),old=select.value;select.replaceChildren();select.append(new Option('Todos os projetos','all'));for(const p of data.projects)select.append(new Option(p,p));select.value=[...select.options].some(o=>o.value===old)?old:'all';
 if(!cur){set('gate-title','Aguardando evidências');set('gate-detail','Importe JUnit / Playwright com o CLI para alimentar o painel.');set('last-run','—');set('last-run-time','Sem registro');document.querySelector('.hero').classList.remove('blocked');set('gate-symbol','·');set('hint-pass-rate','Sem execuções');set('hint-coverage','Sem execuções');set('metric-provenance','Sem evidências importadas');set('data-disclaimer','Importe relatórios para consultar as métricas.');for(const id of ['pass-rate','tests','coverage','flaky','p95','defects'])set('kpi-'+id,'—');set('hint-tests','Sem execuções');$('pass-bar').style.width='0';$('coverage-bar').style.width='0';set('inconsistent','—');chart([]);suites([]);runHistory([]);failures([]);return;}
 const gate=cur.gate_status==='passed';const hero=document.querySelector('.hero');hero.classList.toggle('blocked',!gate);set('gate-symbol',gate?'✓':'!');set('gate-title',gate?'Quality gate passed':'Release blocked');set('gate-detail',gate?'Nenhum bloqueador segundo os critérios configurados.':cur.gate_reasons.join(' • '));set('last-run',cur.build_id);set('last-run-time',datetime(cur.recorded_at));
 const pr=percent(cur.passed,cur.tests-cur.skipped),c=cur.coverage_pct;set('kpi-pass-rate',one(pr));set('hint-pass-rate',`${cur.passed} aprovados · ${cur.failed+cur.errors} falhas`);set('kpi-tests',cur.tests.toLocaleString('pt-BR'));set('hint-tests',`${cur.tests-cur.skipped} executados · ${cur.skipped} ignorados`);set('kpi-coverage',c===null?'—':one(c));set('hint-coverage',c===null?'Relatório de cobertura ausente':'Cobertura do último build');$('pass-bar').style.width=`${pr||0}%`;$('coverage-bar').style.width=`${c||0}%`;
 set('kpi-flaky',fmt(data.current_flaky_retries));set('kpi-p95',cur.p95_ms===null?'—':`${cur.p95_ms.toLocaleString('pt-BR')} ms`);if(!data.defects.length)set('kpi-defects','—');else set('kpi-defects',data.defects.filter(d=>!['closed','resolved','done','cancelled'].includes(d.status)).length);
 set('inconsistent',data.inconsistent_test_candidates);chart(data.trend);suites(data.suites);runHistory(data.runs);failures(data.recent_failures);
 set('metric-provenance',`Fonte: ${cur.sources.length} arquivo(s) de evidência · ${cur.origin==='real'?'EXECUÇÃO REAL':'SINTÉTICA'}`);
 set('data-disclaimer',`Última importação: ${datetime(cur.recorded_at)}. Ausência de relatório não significa zero; significa métrica não medida. Defeitos só aparecem quando importados por JSON.`);
}
function updateCsvLink(project) {
  const link = $('export-csv');
  if (!window.QF_OFFLINE) {
    const params = project === 'all' ? '' : '?' + new URLSearchParams({ project });
    link.href = '/api/analytics/export.csv' + params;
    return;
  }
  const columns = [
    'id', 'project', 'build_id', 'branch', 'environment', 'recorded_at', 'status',
    'tests', 'passed', 'failed', 'errors', 'skipped', 'coverage_pct', 'p95_ms', 'gate_status',
  ];
  const quote = value => {
    let text = String(value ?? '');
    if (typeof value === 'string' && /^[\s]*[=+@-]/.test(text)) text = "'" + text;
    return '"' + text.replaceAll('"', '""') + '"';
  };
  const rows = window.QF_OFFLINE.overview.runs
    .filter(run => project === 'all' || run.project === project)
    .map(run => columns.map(column => quote(run[column])).join(','));
  link.href = 'data:text/csv;charset=utf-8,' + encodeURIComponent([columns.join(','), ...rows].join('\r\n'));
  link.download = 'qualityfabric-runs.csv';
}

function offlineOverview(project, limit) {
  const { overview: source, details } = window.QF_OFFLINE;
  const runs = source.runs.filter(run => project === 'all' || run.project === project).slice(0, limit);
  const current = runs[0] ?? null;
  const currentDetails = current ? details[current.id] : undefined;
  const cases = currentDetails?.cases ?? [];
  const failures = cases
    .filter(test => test.status === 'failed' || test.status === 'error')
    .sort((a, b) => b.seconds - a.seconds);
  const suites = new Map();
  for (const test of cases) {
    const key = JSON.stringify([test.suite, test.status]);
    const entry = suites.get(key) ?? { suite: test.suite, status: test.status, n: 0 };
    entry.n += 1;
    suites.set(key, entry);
  }
  const outcomes = new Map();
  for (const run of runs) {
    for (const test of details[run.id]?.cases ?? []) {
      const key = JSON.stringify([run.project, test.suite, test.name]);
      const statuses = outcomes.get(key) ?? new Set();
      statuses.add(test.status);
      outcomes.set(key, statuses);
    }
  }
  const inconsistent = [...outcomes.values()].filter(
    statuses => statuses.has('passed') && (statuses.has('failed') || statuses.has('error'))
  ).length;
  return {
    ...source, runs, current, trend: [...runs].reverse(), suites: [...suites.values()],
    recent_failures: failures.slice(0, 20), defects: currentDetails?.defects ?? [],
    current_flaky_retries: current ? cases.filter(test => test.flaky).length : null,
    inconsistent_test_candidates: inconsistent,
  };
}

let pendingRequest;
async function reload() {
  const project = $('project-select').value || 'all';
  const limit = $('time-select').value;
  updateCsvLink(project);
  if (window.QF_OFFLINE) {
    display(offlineOverview(project, Number(limit)));
    return;
  }
  const params = new URLSearchParams({ limit });
  if (project !== 'all') params.set('project', project);
  pendingRequest?.abort();
  pendingRequest = new AbortController();
  const { signal } = pendingRequest;
  try {
    const response = await fetch('/api/analytics/overview?' + params, { signal });
    if (!response.ok) throw Error('HTTP ' + response.status);
    const data = await response.json();
    if (!signal.aborted) display(data);
  } catch (error) {
    if (!signal.aborted) set('gate-detail', 'Erro carregando evidências: ' + error.message);
  }
}
$('project-select').addEventListener('change',reload);$('time-select').addEventListener('change',reload);$('reload').addEventListener('click',reload);$('dialog-close').addEventListener('click',()=>$('detail-dialog').close());reload();

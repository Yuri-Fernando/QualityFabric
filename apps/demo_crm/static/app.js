/* A fixed demo-only key is not production authentication. See docs/SECURITY.md. */
const key = 'demo-local-key';
const headers = { 'Content-Type': 'application/json', 'X-API-Key': key };
const status = document.querySelector('#form-status');
const money = cents => new Intl.NumberFormat('pt-BR',{style:'currency',currency:'BRL'}).format(cents/100);
async function request(url, options={}) {
  const response = await fetch(url, { ...options, headers: { ...headers, ...(options.headers || {}) } });
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Verifique os campos informados');
  return data;
}
function addText(node, text) { node.textContent = text; return node; }
async function refresh() {
  try {
    const [metrics, accounts] = await Promise.all([request('/api/v1/metrics'), request('/api/v1/accounts')]);
    document.querySelector('#metric-accounts').textContent = String(metrics.accounts);
    document.querySelector('#metric-invoices').textContent = String(metrics.invoices);
    document.querySelector('#metric-total').textContent = money(metrics.billing_total_cents);
    const list = document.querySelector('#account-list'); list.replaceChildren();
    if (!accounts.length) { list.append(addText(document.createElement('p'),'Nenhum cliente cadastrado.')); return; }
    for(const account of accounts) {
      const row = document.createElement('div'); row.className = 'account';
      const heading = document.createElement('div'); heading.className = 'account-head';
      heading.append(addText(document.createElement('strong'),account.full_name));
      const state = addText(document.createElement('span'),account.status); state.className = 'state'; heading.append(state);
      row.append(heading, addText(document.createElement('small'),`${account.email} • Plano ${account.plan}`)); list.append(row);
    }
  } catch (error) { status.textContent = `Falha ao carregar: ${error.message}`; status.className = 'status error'; }
}
document.querySelector('#refresh').addEventListener('click',refresh);
document.querySelector('#account-form').addEventListener('submit', async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const button = document.querySelector('#submit-account'); button.disabled = true;
  status.className='status'; status.textContent='Ativando cliente...';
  const payload = Object.fromEntries(new FormData(form));
  try { const account = await request('/api/v1/accounts',{method:'POST', body:JSON.stringify(payload)});
    status.textContent = `Cliente ativado. Fatura: ${money(account.amount_cents)}`;
    form.reset(); await refresh();
  } catch(error) { status.textContent = error.message; status.className='status error'; }
  finally { button.disabled=false; }
});
refresh();

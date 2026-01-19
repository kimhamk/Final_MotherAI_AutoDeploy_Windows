
async function ping() {
  try {
    const r = await fetch('/healthz');
    const j = await r.json();
    document.getElementById('health').textContent = j.status || 'unknown';
  } catch(e) {
    document.getElementById('health').textContent = 'error';
  }
}
ping();

async function reloadAgents() {
  const el = document.getElementById('agents');
  el.textContent = 'loading…';
  try {
    const r = await fetch('/api/agents');
    const data = await r.json();
    if (!Array.isArray(data)) { el.textContent = 'bad payload'; return; }
    el.innerHTML = data.map(d => (
      `<div class="agent"><span>${d.marker}</span><span>(${d.id})</span></div>`
    )).join('');
  } catch(e) {
    el.textContent = 'error';
  }
}
reloadAgents();

async function loadAgent() {
  const m = document.getElementById('marker').value.trim();
  if (!m) return;
  const out = document.getElementById('detail');
  out.textContent = 'loading…';
  try {
    const r = await fetch(`/api/agent/${encodeURIComponent(m)}`);
    const j = await r.json();
    out.textContent = JSON.stringify(j, null, 2);
  } catch(e) {
    out.textContent = 'error';
  }
}

async function patchAgent() {
  const m = document.getElementById('marker').value.trim();
  const f = document.getElementById('updField').value.trim();
  const v = document.getElementById('updValue').value.trim();
  if (!m || !f || !v) return;
  const body = { marker: m, updates: { [f]: Number(v) } };
  const out = document.getElementById('detail');
  try {
    const r = await fetch('/api/modify_agent', { method:'POST', headers: { 'Content-Type':'application/json' }, body: JSON.stringify(body) });
    const j = await r.json();
    out.textContent = JSON.stringify(j, null, 2);
  } catch(e) {
    out.textContent = 'error';
  }
}

async function sendChat() {
  const msg = document.getElementById('chatMsg').value.trim();
  if (!msg) return;
  const out = document.getElementById('chatOut');
  out.textContent = 'asking…';
  try {
    const r = await fetch('/chat', { method:'POST', headers: { 'Content-Type':'application/json' }, body: JSON.stringify({ message: msg }) });
    const j = await r.json();
    out.textContent = JSON.stringify(j, null, 2);
  } catch(e) {
    out.textContent = 'error';
  }
}


async function loadLegacyList() {
  const sel = document.getElementById('legacySelector');
  if (!sel) return;
  try {
    const r = await fetch('/legacy/list');
    const j = await r.json();
    const items = Array.isArray(j.launchers) ? j.launchers : [];
    sel.innerHTML = items.map(m => `<option value="${m}">${m}</option>`).join('');
  } catch (e) {
    sel.innerHTML = '<option>(no legacy modules found)</option>';
  }
}

async function runLegacy() {
  const sel = document.getElementById('legacySelector');
  const mod = sel?.value || '';
  const out = document.getElementById('legacyOut');
  out.textContent = 'running…';
  try {
    const r = await fetch('/legacy/run', { method:'POST', headers: { 'Content-Type':'application/json' }, body: JSON.stringify({ module: mod, callable: "main", args: [], kwargs: {} }) });
    const j = await r.json();
    out.textContent = JSON.stringify(j, null, 2);
  } catch(e) {
    out.textContent = 'error: ' + e;
  }
}

loadLegacyList();

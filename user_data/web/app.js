async function loadManifest() {
  const res = await fetch('../results/manifest.json', { cache: 'no-store' });
  if (!res.ok) throw new Error('manifest not found — run a sweep first');
  return await res.json();
}

function uniq(arr) { return [...new Set(arr)]; }

function fillSelect(el, items) {
  el.innerHTML = '';
  items.forEach(v => {
    const opt = document.createElement('option');
    opt.value = v; opt.textContent = v;
    el.appendChild(opt);
  });
}

function makeKPIs(stats) {
  const k = document.getElementById('kpi');
  k.innerHTML = '';
  const entries = [
    ['Trades', stats.trades],
    ['Total Profit %', (stats.profit_total * 100).toFixed(2)],
    ['Mean Profit %', (stats.profit_mean * 100).toFixed(2)],
    ['Max DD %', (stats.max_drawdown * 100).toFixed(2)],
    ['Sharpe', (stats.sharpe ?? 0).toFixed(2)],
    ['Sortino', (stats.sortino ?? 0).toFixed(2)],
    ['Winrate %', (stats.winrate ?? 0).toFixed(2)]
  ];
  for (const [label, v] of entries) {
    const d = document.createElement('div');
    d.innerHTML = `<div style="opacity:.7">${label}</div><div style="font-size:20px;font-weight:700">${v ?? '-'}</div>`;
    k.appendChild(d);
  }
}

let chart;
function renderCurve(curve) {
  const ctx = document.getElementById('chart').getContext('2d');
  const labels = curve.map((p, i) => i);
  const data = curve.map(p => p.value ?? p); // tolerate simple arrays
  if (chart) chart.destroy();
  chart = new Chart(ctx, {
    type: 'line',
    data: { labels, datasets: [{ label: 'Equity', data }] },
    options: { responsive: true, scales: { x: { display: false } } }
  });
}

(async function init(){
  try {
    const manifest = await loadManifest();
    const entries = manifest.entries || [];
    const strategies = uniq(entries.map(e => e.strategy));
    const paramsets = uniq(entries.map(e => e.paramset));
    const selS = document.getElementById('strategy');
    const selP = document.getElementById('paramset');
    fillSelect(selS, strategies);
    fillSelect(selP, paramsets);

    document.getElementById('load').onclick = () => {
      const s = selS.value, p = selP.value;
      const match = entries.find(e => e.strategy === s && e.paramset === p) || entries.find(e => e.strategy === s);
      if (!match) return alert('No entry found for that combo yet.');
      makeKPIs(match.summary.stats || {});
      renderCurve(match.summary.equity_curve || []);
    };
  } catch (e) {
    alert(e.message);
  }
})();

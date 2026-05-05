// ── API layer ── только эти строки меняешь при переходе на внешний API
const API = {
    getAll:  ()  => fetch('/api/entries').then(r => r.json()),
    search:  (q) => fetch('/api/entries/search?q=' + encodeURIComponent(q)).then(r => r.json()),
};

let currentType  = 'all';
let currentQuery = '';

async function load() {
    try {
        const raw      = currentQuery ? await API.search(currentQuery) : await API.getAll();
        const filtered = currentType === 'all' ? raw : raw.filter(e => e.type === currentType);
        render(filtered);
    } catch (err) {
        document.getElementById('results').innerHTML =
            `<div class="state"><h3>Fehler beim Laden</h3><p>${err.message}</p></div>`;
    }
}

function scoreColor(score) {
    if (score >= 0.9) return 'var(--indigo)';
    if (score >= 0.7) return 'var(--indigo-mid)';
    return 'var(--faint)';
}

function render(list) {
    const container = document.getElementById('results');
    document.getElementById('countLabel').innerHTML =
        `<strong>${list.length}</strong> Ergebnis${list.length !== 1 ? 'se' : ''}`;

    if (!list.length) {
        container.innerHTML = `<div class="state"><h3>Keine Ergebnisse</h3><p>Anderen Begriff versuchen.</p></div>`;
        return;
    }

    container.innerHTML = '';
    list.forEach((e, i) => {
        const initials = e.name.split(' ').slice(0, 2).map(w => w[0]).join('').toUpperCase();
        const scorePct = (e.score > 0) ? Math.round(e.score * 100) + '%' : '';

        const card = document.createElement('div');
        card.className = 'card';
        card.style.animationDelay = (i * 30) + 'ms';
        card.innerHTML = `
      <div class="mono ${e.type}">${initials}</div>
      <div class="card-main">
        <div class="card-name">${e.name}</div>
        ${e.organization ? `<div class="card-org">bei ${e.organization}</div>` : ''}
        ${e.description  ? `<div class="card-desc">${e.description}</div>` : ''}
      </div>
      <div class="card-aside">
        <span class="chip ${e.type}">${e.type === 'person' ? 'Person' : 'Unternehmen'}</span>
        ${scorePct ? `<span style="font-size:11px;font-weight:600;color:${scoreColor(e.score)}">${scorePct}</span>` : ''}
        ${e.city ? `<span class="city">
          <svg width="9" height="9" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>
          </svg>${e.city}</span>` : ''}
      </div>`;
        card.addEventListener('click', () => { window.location.href = 'details.html?id=' + e.id; });
        container.appendChild(card);
    });
}

// ── Events ──
const inp = document.getElementById('searchInput');
const clr = document.getElementById('btnClear');

inp.addEventListener('input', debounce(() => {
    currentQuery = inp.value.trim();
    clr.style.display = currentQuery ? 'block' : 'none';
    document.getElementById('pageTitle').textContent = currentQuery ? 'Suchergebnisse' : 'Alle Einträge';
    document.getElementById('pageSub').innerHTML = currentQuery
        ? `Suche nach <strong>"${currentQuery}"</strong>` : '';
    load();
}, 200));

clr.addEventListener('click', () => {
    inp.value = ''; currentQuery = '';
    clr.style.display = 'none';
    document.getElementById('pageTitle').textContent = 'Alle Einträge';
    document.getElementById('pageSub').textContent = '';
    load();
});

document.querySelectorAll('.filter-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        currentType = btn.dataset.type;
        load();
    });
});

function debounce(fn, ms) {
    let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); };
}

load();
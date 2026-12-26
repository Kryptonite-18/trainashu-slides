{
const $ = i => document.getElementById(i);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const safeUrl = u => { u = String(u || ''); return /^https:\/\//.test(u) || /^[a-z0-9][a-z0-9\-\/\.]*$/i.test(u) ? u : ''; };
const DAY0 = new Date(2026, 11, 12);
const dayNo = d => { const [y, m, dd] = String(d).split('-').map(Number); return Math.max(0, Math.round((new Date(y, m - 1, dd) - DAY0) / 864e5)); };
let items = [], arc = 'All', q = '';

function render() {
  const arcs = ['All', ...new Set(items.map(i => i.arc).filter(Boolean))];
  $('arcs').innerHTML = arcs.map(a => `<button class="chip" aria-pressed="${a === arc}" data-a="${esc(a)}">${esc(a)}</button>`).join('');
  const words = q.toLowerCase().split(/\s+/).filter(Boolean);
  const shown = items.filter(i => (arc === 'All' || i.arc === arc) &&
    words.every(w => [i.title, i.arc, i.kind, ...(i.tags || [])].join(' ').toLowerCase().includes(w)));
  $('sDecks').textContent = items.length;
  const now = new Date();
  $('sDay').textContent = Math.max(0, Math.floor((new Date(now.getFullYear(), now.getMonth(), now.getDate()) - DAY0) / 864e5));
  $('count').textContent = shown.length ? `${shown.length} deck${shown.length > 1 ? 's' : ''} found${q ? ` for "${q}"` : ''}` : '';
  const newest = items[0]?.date;
  $('grid').innerHTML = shown.length ? shown.map(i => {
    const u = safeUrl(i.url), p = safeUrl(i.pdf), deep = i.kind === 'Deep dive';
    return `<article class="card${deep ? ' deep' : ''}">${i.date === newest ? '<span class="new">NEW!</span>' : ''}
      <div class="w">WANTED</div>
      <h3>${esc(i.title)}</h3>
      <div class="meta"><span class="arc">${esc(i.arc || 'Side quest')}</span></div>
      <div class="meta"><span class="imp ${i.importance === 'must' ? 'must' : 'good'}">${i.importance === 'must' ? 'Must know' : 'Good to know'}</span><span class="kind">${esc(i.kind || 'Deck')}</span></div>
      <div class="tags">${(i.tags || []).slice(0, 5).map(t => `<span>${esc(t)}</span>`).join('')}</div>
      <div class="bounty"><span>Bounty</span><b>Day ${dayNo(i.date)} of the grind</b></div>
      <div class="acts">${u ? `<a class="btn" href="${esc(u)}"${u.startsWith('https') ? ' target="_blank" rel="noopener"' : ''}>Open deck</a>` : ''}${p ? `<a class="btn alt" href="${esc(p)}" download>PDF ⬇</a>` : ''}${safeUrl(i.alt) ? `<a class="btn alt" href="${esc(safeUrl(i.alt))}" target="_blank" rel="noopener">Slides ▶</a>` : ''}</div>
    </article>`;
  }).join('') : `<div class="empty"><h3>No treasure on that island yet</h3>Nothing matches "${esc(q)}". Try another word, or check back: new decks drop as the voyage goes on.</div>`;
}

$('q').addEventListener('input', e => { q = e.target.value.trim(); render(); });
$('arcs').addEventListener('click', e => { const b = e.target.closest('.chip'); if (b) { arc = b.dataset.a; render(); } });

fetch('decks.json').then(r => r.json()).then(d => {
  items = d.sort((a, b) => String(b.date).localeCompare(String(a.date)) || (b.kind === 'Deep dive') - (a.kind === 'Deep dive'));
  render();
}).catch(() => { $('count').textContent = 'Could not load the decks. Refresh to try again.'; });
}

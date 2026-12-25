{
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
// Headings melt: the Climate Crisis typeface runs from 1979 to 2050.
const heads = [...document.querySelectorAll('h1, h2.big')].filter(h => !h.closest('.post-head'));
const melt = () => { for (const h of heads) {
  const r = h.getBoundingClientRect(), gone = h.tagName === 'H1' ? scrollY / (innerHeight * .55) : 1 - r.top / (innerHeight * .75);
  h.style.fontVariationSettings = `"YEAR" ${Math.round(1979 + 71 * Math.min(1, Math.max(0, gone)))}`;
} };
if (!still) { let due = false; addEventListener('scroll', () => { if (!due) { due = true; requestAnimationFrame(() => { due = false; melt(); }); } }, { passive: true }); melt(); }
// The currents drift, and lift toward the pointer. Same curve as current() in build.py.
const seen = new Set(), mouse = { x: -9, y: 0 };
const curve = (s, i, t, m) => { let d = ''; for (let k = 0; k <= 36; k++) { const x = k / 36;
  const lift = m ? Math.exp(-((x - m.x) ** 2) / .012) * m.y * (1 - i / 22) : 0;
  const y = 96 + i * 5.2 + (44 - i * 1.6) * Math.sin(x * 5.2 + s + t + i * .07) + 15 * Math.sin(x * 11 + s * 2 - t * .7 + i * .16) - lift;
  d += (k ? 'L' : 'M') + (x * 1000).toFixed(0) + ' ' + y.toFixed(1); } return d; };
if (!still) {
  const io = new IntersectionObserver(es => { for (const e of es) e.isIntersecting ? seen.add(e.target) : seen.delete(e.target); });
  document.querySelectorAll('.current').forEach(c => io.observe(c));
  addEventListener('pointermove', e => { mouse.x = e.clientX / innerWidth; mouse.cy = e.clientY; }, { passive: true });
  let last = 0;
  const run = now => { requestAnimationFrame(run); if (now - last < 32) return; last = now;
    for (const c of seen) { const r = c.getBoundingClientRect(), near = Math.max(0, 1 - Math.abs((mouse.cy ?? -999) - (r.top + r.height / 2)) / 320), s = +c.dataset.s;
      c.lift = (c.lift || 0) * .9 + near * 5; const m = { x: mouse.x, y: c.lift }, t = now / 5200;
      c.querySelectorAll('path').forEach(p => { const d = curve(s, +p.dataset.i, t, m); p.setAttribute('d', p.classList.contains('fill') ? d + 'V262H0Z' : d); }); } };
  requestAnimationFrame(run);
}
}

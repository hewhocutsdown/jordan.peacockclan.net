{
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
// Headings melt: the Climate Crisis typeface runs from 1979 to 2050.
const heads = [...document.querySelectorAll('h1, h2.big')].filter(h => !h.closest('.post-head'));
const melt = () => { for (const h of heads) {
  const r = h.getBoundingClientRect(), gone = h.tagName === 'H1' ? scrollY / (innerHeight * .55) : 1 - r.top / (innerHeight * .75);
  h.style.fontVariationSettings = `"YEAR" ${Math.round(1979 + 71 * Math.min(1, Math.max(0, gone)))}`;
} };
if (!still) { let due = false; addEventListener('scroll', () => { if (!due) { due = true; requestAnimationFrame(() => { due = false; melt(); }); } }, { passive: true }); melt(); }
}

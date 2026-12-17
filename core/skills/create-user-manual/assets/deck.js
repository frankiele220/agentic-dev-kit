const slides = document.querySelectorAll('.slide');
const btns   = document.querySelectorAll('.nav button');
const lbl    = document.getElementById('lbl');
const prog   = document.getElementById('progress');
let current  = 1;
function slideFromHash() {
  const h = decodeURIComponent((location.hash || '').replace(/^#/, '')).toLowerCase().trim();
  if (!h) return null;
  const m = h.match(/^(?:slide-?)?(\d+)$/);
  if (m) return parseInt(m[1]);
  return anchors[h] || null;
}
function go(n) {
  if (n < 1) n = slides.length;
  if (n > slides.length) n = 1;
  slides.forEach(s => s.classList.remove('active'));
  btns.forEach(b => b.classList.remove('active'));
  document.querySelector(`.slide[data-idx="${n}"]`).classList.add('active');
  const nb = document.querySelector(`.nav button[data-go="${n}"]`);
  if (nb) nb.classList.add('active');
  lbl.textContent = labels[n - 1];
  current = n;
  document.querySelector('.slide.active').scrollTop = 0;
  if (prog) prog.style.width = (current / slides.length * 100) + '%';
  try { history.replaceState(null, '', '#' + n); } catch (e) {}
}
btns.forEach(b => b.addEventListener('click', () => go(parseInt(b.dataset.go))));
document.addEventListener('keydown', e => {
  if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
  if (e.key === 'ArrowRight' || e.key === ' ') { e.preventDefault(); go(current + 1); }
  if (e.key === 'ArrowLeft') { e.preventDefault(); go(current - 1); }
  if (e.key === 'f' || e.key === 'F') {
    if (!document.fullscreenElement) document.documentElement.requestFullscreen();
    else document.exitFullscreen();
  }
  const num = parseInt(e.key);
  if (num >= 1 && num <= slides.length && e.key.length === 1) go(num);
});
let tsx = 0, tsy = 0;
document.addEventListener('touchstart', e => { tsx = e.touches[0].clientX; tsy = e.touches[0].clientY; }, { passive: true });
document.addEventListener('touchend', e => {
  const dx = e.changedTouches[0].clientX - tsx;
  const dy = e.changedTouches[0].clientY - tsy;
  if (Math.abs(dx) < 50 || Math.abs(dy) > Math.abs(dx)) return;
  if (dx < 0) go(current + 1); else go(current - 1);
}, { passive: true });
window.addEventListener('hashchange', () => { const n = slideFromHash(); if (n) go(n); });
go(slideFromHash() || 1);

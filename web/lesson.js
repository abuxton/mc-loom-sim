// A lesson page: one step at a time or all of them, and the buttons that work the simulated Mega.
const { body } = document;
const $ = (q, el = document) => el.querySelector(q);
const $$ = (q, el = document) => [...el.querySelectorAll(q)];
const steps = $$('.step');
let at = 0;
let all = false;
let player = null;

const isIn = (s, mode) => s.dataset.in === 'both' || s.dataset.in === mode;
const shown = () => steps.filter((s) => isIn(s, body.dataset.mode));

function draw() {
  const list = shown();
  at = Math.max(0, Math.min(at, list.length - 1));
  for (const s of steps) s.classList.toggle('off', all ? !list.includes(s) : s !== list[at]);
  $('.where').textContent = all ? `${list.length} steps` : `Step ${at + 1} of ${list.length}`;
  $('.all').textContent = all ? 'One at a time' : 'Show all';
  for (const b of $$('.back')) b.disabled = all || at === 0;
  for (const b of $$('.next')) b.disabled = all || at === list.length - 1;
  $('.walk-end').hidden = all;
  for (const b of $$('.modes button')) b.setAttribute('aria-pressed', String(b.dataset.mode === body.dataset.mode));
}

// Steps go in the browser's history, so its own Back button works, and so do links to a step.
function go(to) {
  at = to;
  draw();
  history.pushState(null, '', `#${shown()[at].id}`);
  toTop();
}
function toTop() {
  if (all) shown()[at].scrollIntoView();
  else if ($('.walk').getBoundingClientRect().top < 0) $('.walk').scrollIntoView();
}
function setMode(mode) {
  body.dataset.mode = mode;
  if (mode === 'sim') start().catch(failed);
}
/** The step in the address: as this mode has it, or else in the mode that does have it. */
function fromAddress() {
  const n = location.hash.match(/^#(?:step|sim)-(\d+)$/)?.[1];
  if (!n) {
    if (!location.hash) { at = 0; draw(); }
    return;
  }
  const found = steps.filter((s) => s.id === `sim-${n}` || s.id === `step-${n}`);
  if (!found.length) return;
  const here = found.find((s) => isIn(s, body.dataset.mode));
  if (!here) setMode(found[0].dataset.in);
  at = shown().indexOf(here ?? found[0]);
  draw();
  toTop();
}

for (const b of $$('.next')) b.addEventListener('click', () => go(at + 1));
for (const b of $$('.back')) b.addEventListener('click', () => go(at - 1));
$('.all').addEventListener('click', () => { all = !all; draw(); toTop(); });
for (const b of $$('.modes button')) {
  b.addEventListener('click', () => {
    if (b.dataset.mode === body.dataset.mode) return;
    // Stay on the same step if it is in both, or else the nearest one before it.
    const now = steps.indexOf(shown()[at]);
    setMode(b.dataset.mode);
    go(Math.max(0, shown().filter((s) => steps.indexOf(s) <= now).length - 1));
  });
}
addEventListener('popstate', fromAddress);

for (const b of $$('.copy')) {
  if (!navigator.clipboard) break;      // only there over https, or on this computer
  b.hidden = false;
  b.addEventListener('click', async () => {
    await navigator.clipboard.writeText($('pre', b.parentNode).textContent);
    b.textContent = 'Copied';
    setTimeout(() => { b.textContent = 'Copy'; }, 1500);
  });
}

// ── The Mega ─────────────────────────────────────────────────────────
let starting = null;
const start = () => (starting ??= import('./player/built/player.js').then(({ mount }) => {
  player = mount($('#mega'), JSON.parse($('#bench').textContent));
  return player;
}));
const failed = (error) => { $('#mega').textContent = `The simulator could not load: ${error.message}`; };

function toMega() {
  // On a phone the Mega is below the step: bring it into view.
  const bench = $('.bench').getBoundingClientRect();
  if (bench.top > innerHeight * 0.6 || bench.bottom < innerHeight * 0.3) $('.bench').scrollIntoView({ behavior: 'smooth' });
}
for (const b of $$('.run')) {
  b.addEventListener('click', async () => {
    try {
      const p = await start();
      toMega();
      await p.run(b.dataset.sketch, b.dataset.name);
    } catch (error) { failed(error); }
  });
}
for (const b of $$('.fault')) {
  const pull = b.textContent;
  b.addEventListener('click', async () => {
    try {
      const p = await start();
      await p.ready;
      p.fault(b.dataset.part, !p.isBroken(b.dataset.part));
      toMega();
    } catch (error) { failed(error); }
  });
  // The wire can be pulled in the picture too, so the button follows the bench.
  $('#mega').addEventListener('bench', () => {
    const out = player?.isBroken(b.dataset.part) ?? false;
    b.setAttribute('aria-pressed', String(out));
    b.textContent = out ? 'Put it back' : pull;
  });
}

for (const el of $$('.walk, .modes')) el.hidden = false;
body.classList.add('js');
draw();
fromAddress();
if (body.dataset.mode === 'sim') start().catch(failed);

// A lesson page: one step at a time, or all of them.
const $ = (q, el = document) => el.querySelector(q);
const $$ = (q, el = document) => [...el.querySelectorAll(q)];
const steps = $$('.step');
let at = 0;
let all = false;

function draw() {
  steps.forEach((s, i) => s.classList.toggle('off', !all && i !== at));
  $('.where').textContent = all ? `${steps.length} steps` : `Step ${at + 1} of ${steps.length}`;
  $('.all').textContent = all ? 'One at a time' : 'Show all';
  for (const b of $$('.back')) b.disabled = all || at === 0;
  for (const b of $$('.next')) b.disabled = all || at === steps.length - 1;
  $('.walk-end').hidden = all;
}

// Steps go in the browser's history, so its own Back button works, and so do links to a step.
function go(to) {
  at = to;
  draw();
  history.pushState(null, '', `#${steps[at].id}`);
  toStep();
}
function toStep() {
  const bar = $('.walk');
  const gone = steps[at].getBoundingClientRect().top < bar.offsetHeight;
  if (all || gone) steps[at].scrollIntoView();
}
function fromAddress() {
  const i = steps.findIndex((s) => `#${s.id}` === location.hash);
  if (i < 0 && location.hash) return;
  at = Math.max(i, 0);
  draw();
  if (i >= 0) toStep();
}

for (const b of $$('.next')) b.addEventListener('click', () => go(at + 1));
for (const b of $$('.back')) b.addEventListener('click', () => go(at - 1));
$('.all').addEventListener('click', () => { all = !all; draw(); toStep(); });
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

for (const el of $$('.walk')) el.hidden = false;
document.body.classList.add('js');
draw();
fromAddress();

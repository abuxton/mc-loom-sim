// The lesson player: a Mega, the bench wired to it, and its serial monitor.
//
//   import { mount } from './player.js';
//   const player = mount(element, { bench: '../web/bench/day02.json', sketches: '../web/player/sketches/' });
//   await player.run('day02-button_led', 'button_led.ino');
//
// Part of the lesson player. AGPL-3.0-only, see ../LICENSE.
import { Mega } from './mega';
import { pinsOf, solve, type Bench, type Hands } from './circuit';

export interface PlayerConfig { bench: string; sketches: string }

function html<K extends keyof HTMLElementTagNameMap>(name: K, attrs: Record<string, any> = {}, ...children: (Node | string)[]) {
  const el = document.createElement(name);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
  el.append(...children);
  return el;
}

/** The click of a relay: a few milliseconds of noise. */
let audio: AudioContext | null = null;
function click(on: boolean) {
  if (!audio || audio.state !== 'running') return;
  const n = Math.floor(audio.sampleRate * 0.012);
  const buffer = audio.createBuffer(1, n, audio.sampleRate);
  const d = buffer.getChannelData(0);
  for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / (n / 6)) * 0.22;
  const from = audio.createBufferSource();
  const tone = audio.createBiquadFilter();
  tone.type = 'bandpass';
  tone.frequency.value = on ? 2600 : 1800;
  from.buffer = buffer;
  from.connect(tone).connect(audio.destination);
  from.start();
}

export function mount(root: HTMLElement, config: PlayerConfig) {
  const mega = new Mega();
  const hands: Hands = { battery: true, key: false, pressed: new Set(), pulled: new Set(), moved: new Set() };
  let bench: Bench | null = null;
  let label = '';
  let state: 'off' | 'ready' | 'running' = 'off';

  const status = html('span', { class: 'pp-status', role: 'status' }, 'Loading…');
  const stop = html('button', { type: 'button', class: 'pp-button pp-stop', disabled: '' }, 'Stop');
  const reset = html('button', { type: 'button', class: 'pp-button', disabled: '' }, 'Reset');
  const scene = html('div', { class: 'pp-scene', role: 'group', 'aria-label': 'The Mega and its bench' });
  const controls = html('div', { class: 'pp-controls' });
  const out = html('pre', { class: 'pp-console', tabindex: 0, 'aria-label': 'What the Mega says' });
  const line = html('input', { type: 'text', 'aria-label': 'Type to the Mega', placeholder: 'Type here, then Enter', autocapitalize: 'off', autocomplete: 'off', spellcheck: 'false' });
  const form = html('form', { class: 'pp-type' }, html('span', { 'aria-hidden': 'true' }, '>'), line);
  root.classList.add('pp');
  root.replaceChildren(html('div', { class: 'pp-bar' }, status, stop, reset), scene, controls, out, form);

  let text = '';
  let drawn = '';
  const print = (more: string) => {
    text += more.replace(/\r/g, '');
    if (text.length > 20000) text = text.slice(-15000);
  };
  mega.onText = print;

  function set(next: typeof state) {
    state = next;
    root.dataset.state = next;
    status.textContent = next === 'running' ? `Running ${label}` : next === 'ready' ? 'Ready' : 'Off';
    stop.disabled = next !== 'running';
    reset.disabled = !mega.loaded;
  }

  // ── The bench ──────────────────────────────────────────────────────
  const views = new Map<string, Element[]>();
  const show = (kind: string, id: string | number, on: boolean) => {
    for (const el of views.get(`${kind} ${id}`) ?? []) el.classList.toggle('on', on);
  };
  let pins: number[] = [];
  let before = new Set<number>();
  const buttonPins = new Set<number>();
  const refresh: (() => void)[] = [];

  /** Follow the wires, put the answer on the screen, and tell the Mega what its pins see. */
  function settle(bounce = false) {
    if (!bench) return;
    const r = solve(bench, hands, (pin) => mega.drive(pin));
    for (const p of bench.parts) if (p.kind === 'led') show('led', p.id, r.lit.has(p.id));
    show('led', 'L', mega.drive(13) === 'high');
    for (const k of bench.relays) {
      show('relay', k, r.on.has(k));
      show('order', k, r.told.has(k));
      if (r.on.has(k) !== before.has(k)) click(r.on.has(k));
    }
    before = r.on;
    show('rail', 'ign', r.ignition);
    if (!mega.loaded) return;
    for (const pin of pins) {
      const drive = mega.drive(pin);
      if (drive === 'high' || drive === 'low') continue;
      const level = r.reads(pin);
      if (level !== null) mega.hear(pin, level, bounce && buttonPins.has(pin) ? Math.floor(Math.random() * 4) : 0);
      else if (Math.random() < 0.08) mega.hear(pin, Math.random() < 0.5);     // joined to nothing, so it drifts
    }
  }

  function press(id: string, down: boolean) {
    if (down) hands.pressed.add(id); else hands.pressed.delete(id);
    show('button', id, down);
    settle(true);
  }

  function drawHands() {
    if (!bench) return;
    show('battery', 'on', hands.battery);
    show('key', 'on', hands.key);
    const moved = bench.moves.filter((m) => hands.moved.has(m.id));
    for (const p of bench.parts) {
      if (p.kind !== 'wire' && p.kind !== 'resistor') continue;
      show('wire', p.id, hands.pulled.has(p.id) || moved.some((m) => m.pull === p.id));
      if (p.spare) for (const el of views.get(`wire ${p.id}`) ?? []) el.classList.toggle('fitted', moved.some((m) => m.add === p.id));
    }
    for (const f of refresh) f();
    settle();
    root.dispatchEvent(new Event('bench'));
  }

  /** Pull a wire out, or put it back. The name is a part's, or one of the bench's moves. */
  function fault(id: string, broken = true) {
    const which = bench?.moves.some((m) => m.id === id) ? hands.moved : hands.pulled;
    if (broken) which.add(id); else which.delete(id);
    drawHands();
  }
  function mend() { hands.pulled.clear(); hands.moved.clear(); drawHands(); }
  const isBroken = (id: string) => hands.pulled.has(id) || hands.moved.has(id);

  function pressable(el: Element, id: string) {
    let held = false;
    const go = (down: boolean) => { if (el instanceof HTMLElement) el.setAttribute('aria-pressed', String(down)); press(id, down); };
    el.addEventListener('pointerdown', (e: any) => {
      e.preventDefault();
      if (el instanceof HTMLElement) el.focus({ preventScroll: true });
      if (e.shiftKey || e.ctrlKey) { held = !held; go(held); return; }
      held = false;
      el.setPointerCapture(e.pointerId);
      go(true);
    });
    const up = () => { if (!held) go(false); };
    for (const end of ['pointerup', 'pointercancel', 'blur']) el.addEventListener(end, end === 'blur' ? () => { if (!held && hands.pressed.has(id)) go(false); } : up);
    el.addEventListener('contextmenu', (e) => e.preventDefault());
    el.addEventListener('keydown', (e: any) => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); if (!e.repeat) go(true); } });
    el.addEventListener('keyup', (e: any) => { if (e.key === ' ' || e.key === 'Enter') up(); });
  }

  function toggle(words: string, get: () => boolean, change: (on: boolean) => void) {
    const box = html('input', { type: 'checkbox', role: 'switch' });
    box.addEventListener('change', () => { change(box.checked); drawHands(); });
    refresh.push(() => { box.checked = get(); });
    return html('label', { class: 'pp-switch' }, box, words);
  }

  function build(b: Bench) {
    bench = b;
    scene.innerHTML = b.svg;                    // our own file, made by web/bench.py
    for (const kind of ['led', 'relay', 'order', 'wire', 'button', 'battery', 'key', 'rail']) {
      for (const el of scene.querySelectorAll(`[data-${kind}]`)) {
        const key = `${kind} ${el.getAttribute(`data-${kind}`)}`;
        views.set(key, [...(views.get(key) ?? []), el]);
      }
    }
    pins = pinsOf(b);
    const buttons = b.parts.filter((p) => p.kind === 'button');
    for (const p of buttons) {
      const pin = b.parts.find((w) => w.kind === 'wire' && w.a.startsWith('mega:') && (w.b === p.a || w.b === p.b));
      if (pin) buttonPins.add(+pin.a.slice(5));
      for (const el of views.get(`button ${p.id}`) ?? []) pressable(el, p.id);
    }
    if (!b.parts.length) return;

    const row = html('div', { class: 'pp-row' });
    if (b.key) {
      row.append(toggle('Key', () => hands.key, (on) => { hands.key = on; }));
      for (const el of views.get('key on') ?? []) el.addEventListener('click', () => { hands.key = !hands.key; drawHands(); });
    }
    for (const p of buttons) {
      const el = html('button', { type: 'button', class: 'pp-push', 'aria-pressed': 'false' }, html('i', { style: `background:${p.cap}` }), p.label);
      pressable(el, p.id);
      row.append(el);
    }
    row.append(toggle('Battery', () => hands.battery, (on) => { hands.battery = on; }));
    controls.append(row);

    const pick = html('select', { 'aria-label': 'Break something' }, html('option', { value: '' }, 'Pull a wire out…'));
    const breakable = [...b.moves, ...b.parts.filter((p) => (p.kind === 'wire' || p.kind === 'resistor') && !p.spare)];
    for (const p of breakable) pick.append(html('option', { value: p.id }, p.label));
    pick.addEventListener('change', () => { if (pick.value) fault(pick.value); pick.value = ''; });
    const back = html('button', { type: 'button' }, 'Put it back');
    back.addEventListener('click', mend);
    const said = html('p', { class: 'pp-hint', role: 'status' });
    refresh.push(() => {
      const broken = breakable.filter((p) => isBroken(p.id));
      back.disabled = !broken.length;
      said.textContent = broken.length ? `Out: ${broken.map((p) => p.label).join('; ')}.`
        : buttons.length > 1 ? 'To hold one button while you press another, Shift-click it. Select a wire in the picture to pull it out.'
          : 'Select a wire in the picture to pull it out.';
    });
    for (const p of b.parts) {
      if (p.kind !== 'wire' || p.spare) continue;
      for (const el of views.get(`wire ${p.id}`) ?? []) {
        el.append(document.createElementNS('http://www.w3.org/2000/svg', 'title'));
        el.lastElementChild!.textContent = p.label;
        el.addEventListener('click', () => fault(p.id, !isBroken(p.id)));
      }
    }
    controls.append(html('div', { class: 'pp-row' }, pick, back), said);
  }

  const get = async (url: string) => {
    const answer = await fetch(url);
    if (!answer.ok) throw new Error(`${url}: ${answer.status}`);
    return answer;
  };
  const ready = get(config.bench).then((a) => a.json()).then((b: Bench) => { build(b); set('ready'); drawHands(); return true; })
    .catch((error) => { status.textContent = 'The bench did not load'; print(`${error.message}\nCheck your connection, then reload the page.\n`); return false; });

  // ── The Mega ───────────────────────────────────────────────────────
  async function run(sketch: string, name = sketch) {
    try { audio ??= new AudioContext(); void audio.resume(); } catch { /* no sound, then */ }
    if (!(await ready)) return false;
    try {
      const hex = await (await get(`${config.sketches}${sketch}.hex`)).text();
      mega.load(hex);
    } catch (error: any) {
      print(`Could not load the sketch (${error.message}). Check your connection, then press Run again.\n`);
      return false;
    }
    label = name;
    text = '';
    settle();
    mega.start();
    set('running');
    return true;
  }
  stop.addEventListener('click', () => { mega.stop(); settle(); set('ready'); });
  reset.addEventListener('click', () => { text = ''; mega.reset(); settle(); mega.start(); set('running'); });
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    if (state !== 'running') print('Nothing is running yet. Press Run on a sketch first.\n');
    else { print(`> ${line.value}\n`); mega.type(line.value); }
    line.value = '';
  });

  const frame = () => {
    if (state === 'running') settle();
    if (text !== drawn) {
      const end = out.scrollHeight - out.scrollTop - out.clientHeight < 30;
      out.textContent = drawn = text;
      if (end) out.scrollTop = out.scrollHeight;
    }
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
  return { run, fault, mend, isBroken, ready, mega, get output() { return text; } };
}

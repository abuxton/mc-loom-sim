// Runs the compiled sketches on the simulated Mega with each day's bench round it, and checks
// what the lessons say happens, faults and all.   npm ci && npm test
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { bundle } from './build.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
globalThis.requestAnimationFrame = () => 1;
globalThis.cancelAnimationFrame = () => {};
const made = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'loom-')), 'testing.mjs');
await bundle(path.join(here, 'velxio'), path.join(here, 'src/testing.ts'), made);
const { Mega, pinsOf, solve } = await import(pathToFileURL(made));
const MS = 16000;

class Desk {
  constructor(day, sketch) {
    this.bench = JSON.parse(fs.readFileSync(path.join(here, `../bench/day0${day}.json`), 'utf8'));
    this.hands = { battery: true, key: false, pressed: new Set(), pulled: new Set(), moved: new Set() };
    this.pins = pinsOf(this.bench);
    this.said = '';
    this.mega = new Mega();
    this.mega.onText = (t) => { this.said += t; };
    this.mega.load(fs.readFileSync(path.join(here, `sketches/day0${day}-${sketch}.hex`), 'utf8'));
    this.wait(100);
  }
  look() {
    const r = solve(this.bench, this.hands, (p) => this.mega.drive(p));
    for (const p of this.pins) {
      if (['high', 'low'].includes(this.mega.drive(p))) continue;
      this.mega.hear(p, r.reads(p) ?? Math.random() < 0.5);
    }
    return r;
  }
  /** Let time pass, a screen's frame at a time. Returns every lamp that lit and relay that pulled in. */
  wait(ms) {
    const seen = { lit: new Set(), on: new Set() };
    for (let t = 0; t < ms; t += 16) {
      const r = this.look();
      for (const k of ['lit', 'on']) for (const x of r[k]) seen[k].add(x);
      const end = this.mega.sim.getCurrentCycles() + 16 * MS;
      while (this.mega.sim.getCurrentCycles() < end) this.mega.sim.step();
    }
    return seen;
  }
  hold(ids, ms) { for (const i of ids) this.hands.pressed.add(i); const s = this.wait(ms); this.hands.pressed.clear(); return s; }
  type(line, ms = 200) { this.said = ''; this.mega.type(line); this.wait(ms); return this.said; }
}
const has = (seen, ...ids) => assert.deepEqual([...seen].sort(), [...ids].sort());
const [LEFT, RIGHT] = ['BAR_BUTTONS-0', 'BAR_BUTTONS-1'];
const LEFT_LAMPS = ['FRONT_LEDS-0', 'REAR_LEDS-0'];
const LAMPS = [...LEFT_LAMPS, 'FRONT_LEDS-1', 'REAR_LEDS-1'];

test('Day 1: the L light flashes 90 times a minute, and hello answers', () => {
  const d = new Desk(1, 'flasher');
  let flips = 0; let was = d.mega.drive(13);
  for (let i = 0; i < 625; i++) { d.wait(16); const now = d.mega.drive(13); if (now !== was) flips++; was = now; }
  assert.ok(Math.abs(flips / 2 - 15) <= 1, `${flips / 2} flashes in ten seconds`);
  const h = new Desk(1, 'hello');
  assert.match(h.said, /hello from the Mega/);
  assert.match(h.type('oi'), /you said: oi/);
  assert.match(h.type('status'), /running for/);
});

test('Day 2: the button lights AUX2, and one earth wire takes out both', () => {
  const d = new Desk(2, 'button_led');
  has(d.wait(50).lit, 'BATT_LED');
  has(d.hold(['BUTTON'], 100).lit, 'BATT_LED', 'AUX_LED');
  d.wait(50);
  d.hands.pulled.add('GND_WIRE');
  has(d.hold(['BUTTON'], 100).lit, 'BATT_LED');
  d.hands.pressed.add('BUTTON');
  assert.match(d.type('status'), /in +AUX2=0/);
  d.hands.pulled.clear();
  has(d.wait(100).lit, 'BATT_LED', 'AUX_LED');
  d.hands.pressed.clear(); d.wait(50);
  d.hands.pulled.add('BATT_RES');
  has(d.wait(50).lit);
  d.hands.pulled.clear();
  d.hands.moved.add('dead-rail');
  has(d.wait(50).lit);
});

test('Day 3: the relay clicks, until its coil is starved', () => {
  const d = new Desk(3, 'relay_click');
  const s = d.wait(4200);
  has(s.on, 1); has(s.lit, 'BATT_LED', 'IGN_LED');
  d.hands.pulled.add('COIL_FEED');
  let told = false;
  for (let i = 0; i < 260; i++) { d.wait(16); const r = d.look(); told ||= r.told.has(1); has(r.on); }
  assert.ok(told, 'the little light carries on');
});

test('Day 3: the key works the ignition, and the faults are as described', () => {
  const d = new Desk(3, 'loom');
  has(d.wait(200).on);
  d.hands.key = true; d.wait(100);
  has(d.wait(50).lit, 'BATT_LED', 'IGN_LED');
  d.hands.pulled.add('IGN_FEED');
  const s = d.wait(100);
  has(s.on, 1); has(s.lit, 'BATT_LED');
  assert.match(d.type('status'), /IGN=1/);
  d.hands.pulled.clear(); d.hands.key = false; d.wait(200);
  has(d.wait(50).on);
  d.hands.pulled.add('PULL_EARTH');
  assert.equal(d.look().reads(22), null, 'nothing holds the pin');
});

test('Day 4: every button says its name, one earth takes out five, and a chafed wire holds on', () => {
  const d = new Desk(4, 'loom');
  d.hands.key = true; d.wait(200);
  ['left', 'right', 'light', 'start', 'horn'].forEach((name, i) => {
    d.said = ''; d.hold([`BAR_BUTTONS-${i}`], 150); d.wait(600);
    assert.match(d.said, new RegExp(`${name}: tap`));
  });
  d.hold(['BUTTON'], 100); has(d.wait(100).lit, 'BATT_LED', 'IGN_LED', 'AUX_LED');
  d.hands.pulled.add('BAR_EARTH'); d.said = '';
  for (let i = 0; i < 5; i++) { d.hold([`BAR_BUTTONS-${i}`], 150); d.wait(100); }
  assert.equal(d.said, '');
  d.hold(['BUTTON'], 100); d.wait(100); assert.match(d.said, /aux2/);
  d.hands.pulled.clear(); d.hands.moved.add('chafed'); d.said = '';
  d.wait(1500); assert.match(d.said, /left: hold/); assert.match(d.type('status'), /LEFT=1/);
});

test('Day 4: a bouncing button is counted', () => {
  const d = new Desk(4, 'bounce');
  assert.match(d.hold(['BUTTON'], 100) && d.said, /press +moves: 1 /);
});

test('Day 5: delay misses taps that millis sees', () => {
  const d = new Desk(5, 'flasher');
  const taps = () => { for (let i = 0; i < 10; i++) { d.hold([LEFT], 80); d.wait(110); } return +/seen +(\d+)/.exec((d.wait(900), d.type('status', 800)))[1]; };
  assert.ok(taps() < 8);
  d.type('millis', 800);
  assert.equal(taps(), 10);
});

test('Day 5: tap, hold, hazards with the key off, and the two faults', () => {
  const d = new Desk(5, 'loom');
  d.hands.key = true; d.wait(200);
  let s = d.hold([LEFT], 1200);
  has(s.on, 1, 5); has(s.lit, 'BATT_LED', 'IGN_LED', 'TELL_LED', ...LEFT_LAMPS);
  d.hands.pulled.add('LINKS-0');
  has(d.wait(800).lit, 'BATT_LED', 'IGN_LED', 'TELL_LED', 'FRONT_LEDS-0');
  d.hands.pulled.clear();
  d.hold([LEFT], 100); d.wait(800); has(d.wait(800).on, 1);
  d.hold([LEFT, RIGHT], 2300); d.hands.key = false; d.wait(200);
  s = d.wait(800);
  has(s.on, 5, 6); has(s.lit, 'BATT_LED', 'TELL_LED', ...LAMPS);
  assert.match(d.type('status'), /state +OFF[\s\S]*turn +hazards/);
  d.hands.pulled.add('LAMP_EARTH');
  s = d.wait(800);
  has(s.on, 5, 6); has(s.lit, 'BATT_LED', 'TELL_LED');
});

test('Day 5: a setting survives a reset', () => {
  const d = new Desk(5, 'loom');
  assert.match(d.type('set cancel 30'), /cancel 30/);
  d.mega.reset(); d.wait(100);
  assert.match(d.type('get'), /cancel 30/);
});

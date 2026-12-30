// What the bench does: which lamps have a way round, which relays pull in, and what each of
// the Mega's pins sees. It follows the wires, so a wire that's out matters wherever it goes.
// It works in joined and not joined, not in volts and amps.
//
// Part of the lesson player. AGPL-3.0-only, see ../LICENSE.

export interface Part { id: string; kind: 'wire' | 'resistor' | 'led' | 'button'; a: string; b: string; label: string; cap?: string; spare?: boolean }
export interface Move { id: string; label: string; pull: string; add: string }
export interface Bench { day: number; svg: string; parts: Part[]; relays: number[]; moves: Move[]; battery: boolean; key: boolean }
export interface Hands { battery: boolean; key: boolean; pressed: Set<string>; pulled: Set<string>; moved: Set<string> }
/** What the Mega is doing with a pin: driving it, or only listening. */
export type Drive = 'high' | 'low' | 'pullup' | 'open';
export interface Result {
  lit: Set<string>;
  /** Relays whose contacts have moved, and those that have only been told to. */
  on: Set<number>;
  told: Set<number>;
  ignition: boolean;
  /** What a listening pin reads. null: joined to nothing, so it could be either. */
  reads(pin: number): boolean | null;
}

class Joined {
  private parent = new Map<string, string>();
  find(n: string): string {
    let p = n;
    while (this.parent.has(p)) p = this.parent.get(p)!;
    return p;
  }
  join(a: string, b: string) {
    const [x, y] = [this.find(a), this.find(b)];
    if (x !== y) this.parent.set(x, y);
  }
  same(a: string, b: string) { return this.find(a) === this.find(b); }
}

export function solve(bench: Bench, hands: Hands, drive: (pin: number) => Drive): Result {
  const out = new Set(hands.pulled);
  const added = new Set<string>();
  for (const m of bench.moves) if (hands.moved.has(m.id)) { out.add(m.pull); added.add(m.add); }
  const parts = bench.parts.filter((p) => !out.has(p.id) && (!p.spare || added.has(p.id)));
  const resistors = parts.filter((p) => p.kind === 'resistor');
  const pins = new Set<number>();
  for (const p of bench.parts) for (const n of [p.a, p.b]) { const m = /^mega:(\d+)$/.exec(n); if (m) pins.add(+m[1]); }

  let on = new Set<number>();
  let told = new Set<number>();
  let nets = new Joined();
  for (let round = 0; round < 6; round++) {
    nets = new Joined();
    for (const p of parts) if (p.kind === 'wire' || (p.kind === 'button' && hands.pressed.has(p.id))) nets.join(p.a, p.b);
    if (hands.key) nets.join('key:1', 'key:2');
    for (const k of bench.relays) nets.join(`relay:COM${k}`, on.has(k) ? `relay:NO${k}` : `relay:NC${k}`);
    // The signal half: the Mega's 5V, through the board's light, to a pin that's LOW.
    const lows = ['mega:GND', ...[...pins].filter((p) => drive(p) === 'low').map((p) => `mega:${p}`)];
    told = new Set(bench.relays.filter((k) => nets.same('relay:VCC', 'mega:5V') && lows.some((n) => nets.same(n, `relay:IN${k}`))));
    // The coil half has a supply of its own.
    const coils = hands.battery && nets.same('relay:JD-VCC', 'BATT') && nets.same('relay:GND', 'EARTH');
    const next = new Set(coils ? told : []);
    const settled = next.size === on.size && [...next].every((k) => on.has(k));
    on = next;
    if (settled) break;
  }

  // Two supplies: the battery and the Mega. Current has to get back to the one it came from.
  const shared = nets.same('EARTH', 'mega:GND');
  const plus = { battery: hands.battery ? ['BATT'] : [], mega: ['mega:5V', ...[...pins].filter((p) => drive(p) === 'high').map((p) => `mega:${p}`)] };
  const minus = { battery: ['EARTH'], mega: ['mega:GND', ...[...pins].filter((p) => drive(p) === 'low').map((p) => `mega:${p}`)] };
  const touches = (net: string, ends: string[]) => ends.some((e) => nets.same(net, e));
  const past = (net: string) => resistors.flatMap((r) => (nets.same(r.a, net) ? [r.b] : nets.same(r.b, net) ? [r.a] : []));

  const lit = new Set<string>();
  for (const led of parts) {
    if (led.kind !== 'led') continue;
    const back = past(led.b);
    const goes = (from: 'battery' | 'mega', to: 'battery' | 'mega') => touches(led.a, plus[from]) && back.some((n) => touches(n, minus[to]));
    if (goes('battery', 'battery') || goes('mega', 'mega') || (shared && (goes('battery', 'mega') || goes('mega', 'battery')))) lit.add(led.id);
  }

  const reads = (pin: number) => {
    const n = `mega:${pin}`;
    const earth = (net: string) => nets.same(net, 'mega:GND');
    if (earth(n)) return false;
    if (nets.same(n, 'mega:5V') || (shared && hands.battery && nets.same(n, 'BATT'))) return true;
    if (past(n).some(earth)) return false;
    return drive(pin) === 'pullup' ? true : null;
  };
  return { lit, on, told, ignition: hands.battery && nets.same('IGN', 'BATT'), reads };
}

/** The Mega's pins that the bench uses, or that are on the board itself. */
export function pinsOf(bench: Bench): number[] {
  const found = new Set<number>([13]);
  for (const p of bench.parts) for (const n of [p.a, p.b]) { const m = /^mega:(\d+)$/.exec(n); if (m) found.add(+m[1]); }
  return [...found];
}

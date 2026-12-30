// A simulated Arduino Mega: Velxio's AVR simulator, plus what the bench needs to know of it.
//
// Part of the lesson player. AGPL-3.0-only, see ../LICENSE.
import { AVRSimulator } from 'velxio/simulation/AVRSimulator';
import { PinManager } from 'velxio/simulation/PinManager';
import type { Drive } from './circuit';

// Pin to port and bit, for the pins the loom uses, with each port's DDR address. PORT is the next one up.
const DDR = { A: 0x21, B: 0x24, C: 0x27, D: 0x2a, G: 0x33, H: 0x101, L: 0x10a };
const PINS: Record<number, [keyof typeof DDR, number]> = {
  6: ['H', 3], 7: ['H', 4], 13: ['B', 7],
  22: ['A', 0], 23: ['A', 1], 24: ['A', 2], 25: ['A', 3], 26: ['A', 4], 27: ['A', 5], 28: ['A', 6], 29: ['A', 7],
  30: ['C', 7], 31: ['C', 6], 32: ['C', 5], 33: ['C', 4], 34: ['C', 3], 35: ['C', 2], 36: ['C', 1], 37: ['C', 0],
  38: ['D', 7], 39: ['G', 2], 40: ['G', 1], 41: ['G', 0],
  42: ['L', 7], 43: ['L', 6], 44: ['L', 5], 45: ['L', 4], 46: ['L', 3], 47: ['L', 2], 48: ['L', 1], 49: ['L', 0],
};

export class Mega {
  readonly sim = new AVRSimulator(new PinManager(), 'mega');
  onText: (text: string) => void = () => {};
  loaded = false;
  private levels = new Map<number, boolean>();

  constructor() { this.sim.onSerialData = (c: string) => this.onText(c); }

  load(hex: string) {
    this.sim.stop();
    this.sim.loadHex(hex);
    this.loaded = true;
    this.levels.clear();
  }
  start() { this.sim.start(); }
  /** What Reset does, and unplugging it: the sketch starts again, and the EEPROM keeps what it had. */
  reset() { this.sim.reset(); this.levels.clear(); }
  stop() { this.sim.reset(); this.levels.clear(); }
  type(line: string) { this.sim.serialWrite(line + '\n'); }

  drive(pin: number): Drive {
    const at = PINS[pin];
    const data = (this.sim as any).cpu?.data as Uint8Array | undefined;
    if (!at || !data || !this.loaded) return 'open';
    const [port, bit] = at;
    const high = (data[DDR[port] + 1] >> bit) & 1;
    if ((data[DDR[port]] >> bit) & 1) return high ? 'high' : 'low';
    return high ? 'pullup' : 'open';
  }

  /** Put a level on a pin that's listening. A button's contacts bounce for a moment first. */
  hear(pin: number, level: boolean, bounces = 0) {
    if (this.levels.get(pin) === level) return;
    this.levels.set(pin, level);
    let at = this.sim.getCurrentCycles();
    if (!bounces || !this.sim.isRunning()) { this.sim.setPinState(pin, level); return; }
    for (let i = 0; i <= bounces * 2; i++) {
      at += 16 * (20 + Math.floor(Math.random() * 400));          // 20 to 420 millionths of a second apart
      this.sim.schedulePinChange(pin, i % 2 === 0 ? level : !level, at);
    }
  }
}

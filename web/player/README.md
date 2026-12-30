# The simulated Mega

This folder puts a working Arduino Mega on a web page, wired to a day's bench, with its serial monitor underneath. It runs the same compiled sketches as a real one. The [lesson pages](../README.md) use it. It needs no account, no server of its own and no build step.

It's the Mega cousin of [pihut-advent's simulated Pico](https://github.com/abuxton/pihut-advent/tree/main/web/player).

## What it is

| | |
|---|---|
| Simulator | [Velxio](https://github.com/davidmonterocrespo24/velxio) 3.0.0, by David Montero Crespo and contributors |
| Exact version | commit [`dcb86dd`](https://github.com/davidmonterocrespo24/velxio/tree/dcb86dd9f38f92f26c0da79426383b77b0e32104), also in [`velxio/COMMIT`](velxio/COMMIT) |
| Underneath | [avr8js](https://github.com/wokwi/avr8js) 0.21.1, which emulates the Mega's chip |
| Licence | **AGPL-3.0**, for this whole folder. See [Licence](#licence) |

What's Velxio's and what's ours:

- [`velxio/`](velxio) holds the 58 files of Velxio's that the player needs, unchanged. That's the simulator, not the velxio.dev editor.
- [`src/mega.ts`](src/mega.ts) loads a sketch, and says what each pin is doing.
- [`src/circuit.ts`](src/circuit.ts) follows the wires: which lamps are lit, which relays have pulled in and what each pin reads.
- [`src/player.ts`](src/player.ts) puts it together on the page.
- [`sketches/`](sketches) holds the compiled sketches. The controller grows a module a day, so each day's is made from that day's git tag.
- [`built/`](built) is what pages load.

The bench isn't here. [`../bench.py`](../bench.py) makes it from `tools/breadboard.py`, the same lists that draw the wiring pictures.

## Change it

After changing anything in `src/` or `player.css`, with Node 20 or later, from this folder:

```bash
npm ci
npm run build
npm test
```

`npm test` runs every compiled sketch with its bench round it, and checks what the lessons say happens: the flash rate, the tap that `delay` misses, the hazards with the key off, and each fault.

After changing a sketch, or tagging a new day, from the top of the repository:

```bash
python3 web/sketches.py       # needs arduino-cli, as Day 1 installs it
```

`make test` says when that's needed. A new day also needs a line in `SKETCHES` in `web/sketches.py`, its last wiring step in `WIRED` in `web/bench.py`, and its steps in `web/simulator.py`. A new sort of part needs drawing in `bench.py` and a rule in `circuit.ts`. A new pin might need a line in `PINS` in `mega.ts`.

To move to a newer Velxio, clone it and name the clone. This copies the files the player needs into `velxio/` and records the commit:

```bash
git clone https://github.com/davidmonterocrespo24/velxio.git ../../tmp/velxio
node build.mjs --from ../../tmp/velxio
```

## What it can't do

- It knows joined from not joined, not volts and amps. The wrong resistor makes no difference, and nothing gets hot.
- You can pull wires out and put them back, but not wire it up yourself.
- Sketches are compiled beforehand, so the page can show the code but not change it.
- A pin joined to nothing drifts at random, and buttons bounce at random. Real ones have habits.
- Settings in the EEPROM last until you run another sketch or leave the page.

## Licence

Everything in `web/player/` is under the [GNU Affero General Public License 3.0](LICENSE), because it's built from Velxio, which is. The rest of this repository keeps its own [licence](../../LICENSE).

If you use it on another site, publish the source of what you serve, with any changes you made, under the same licence, and link to it from the page. If you didn't change it, a link to this folder does that.

It also contains [avr8js](https://github.com/wokwi/avr8js), under the MIT licence in [`licences/`](licences). The Mega's picture is from [Wokwi Elements](https://github.com/wokwi/wokwi-elements), also MIT: its notice is in the picture itself.

# Day 5 notes

- Step 12: no green light, though everything else worked. `status` showed `state IGN` and all the buttons, so Day 4's controller was still on: the flasher upload hadn't landed. Works now.
- Step 13 now says what `status` looks like if the upload didn't land.
- Step 14: on `delay` it missed about 4 taps in 5. On `millis` it saw 9 out of 10.
- Step 18, from the monitor: LEFT with the key off did nothing. Tap: comes on, then off by itself. Hold: stays on, and the next tap stops it. Pressing the other side swaps over. Key off stops it. All as planned.
- The half-second press (the one that cancels itself after 20 seconds) isn't in that log: every one was a tap or a hold.
- Step 24, relays and lamps wired: `ignition on`, and `status` says `state IGN`, `LOCK=1`, `IGN=1`, `TURNL=0 TURNR=0`, `turn off`.
- Steps 26 to 28 said things like "Type status: state OFF". That reads as if you type all of it, and the monitor says `don't know 'state OFF'. Try help`. Reworded.
- Got to the end of the lesson. Step 33 stopped because it only runs from main, as it should.
- Tidied up: ties round the wires, and the short ones made longer by joining jumpers end to end, so the boards sit better.
- Photos in tmp: the lamp board half wired (2A680FAD), the bench with the wires tied (653D8EAE, 26010459). IMG_0930.mov is the blinkers, then the monitor. From about 15 seconds there's a face reflected in the screen, so the blog clip stops before that.

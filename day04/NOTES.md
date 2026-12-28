# Day 4 notes

- Straightened the breakout's pins and put it back on the Mega.
- Key did nothing afterwards: battery lamp lit, relay and ignition LED off, `status` said `LOCK=0` with the key on or off.
- It was the 5V on the breakout. The screws are a little loose.
- With the 5V screw tight, the blue ignition LED came on and the resistor on D22 smoked. Replaced it.
- It was a 10 ohm, not a 10k, fitted on Day 3. Nearly the same to look at: gold fourth stripe instead of red. The strips are marked 10 and 10K.
- Photos in tmp: the two strips with the burnt one (47DE7DB6), and the bench working with the key on (B434B09E).
- After that the key worked: `ignition on` and `ignition off` each time it was turned.
- The monitor step only printed a command, which wasn't clear. It opens the monitor now, and `status` works in every sketch.
- The key's meant to be dead while the bounce sketch is on. The lesson didn't say so, and now it does.
- Upload failed with `Resource busy`: the monitor was still open.
- Colour coded the handlebar board: LEFT yellow, RIGHT white, LIGHT green, START grey, HORN orange. Pictures match. RIGHT was red to start with (it is in the photos), then swapped to keep red for power and black for earth.
- Photos in tmp: the coloured earth wires on the handlebar board, before the buttons (BBC60FFE, 5E75E8E9).
- Wired the handlebar board in before the buttons came: five signals from the breakout, five short earths.
- The whole project now lives on a really useful box lid, used as a base.
- Photos in tmp: all wired in, no handlebar buttons yet (863D16BA), and the whole bench on the lid (598CDD1A). Desk in the background, so crop for the blog.
- It looks more and more like something a Gremlin made to catch Gizmo.
- No buttons yet, so finished the lesson with a jumper instead. To run again with real buttons when they arrive, and take a final photo.

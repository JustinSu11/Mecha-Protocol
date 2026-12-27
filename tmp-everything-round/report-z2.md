# The Mechyard, crates on the iPhone, music (section Q, what was left)

Local copy only (`everything-q-map.rbxl` with the game's code). Nothing uploaded, saved in the shared place or published. Two matches with 15 bots.

**Result: all passed, no red line from the game.** The one red line in the log came from a test command of mine. Free memory: 30.8 GB before, 16.6 GB right after Play. My Studio peaked at 16.2 GB.

## 102. The fallen giant from far away: passed

- Level 1, from a lift about 2,800 studs from its middle (e403), from behind its feet (e404) and from the air (e405): a lying mech with plates, ribs, head and hands. Before it was crumpled metal (e309).
- Levels 3 and 10 look the same from the same place (e406, level 10).
- Level 1, camera 1,900 studs (e407) and 700 studs (e408) from its nearest point: same size, same place. Its picture is a bit soft: big panels are clear, small print isn't. At 700 studs you notice it, at 1,300 hardly.
- I compared still pictures. I didn't watch the moment when the near model takes over.
- Level 1 for 20 seconds: 60 frames a second, slowest 1% 29 ms.

## 103. Boulders: passed

- The one at 15557/1668 sits in the slope, no light under it (e413).
- Around the arena at level 21 in six views, instead of one slow flight (two of them: e414, e415): no boulder floats. Two more views had the camera inside a cliff, so I took those again from higher up.
- **Not a fault:** in e416 the ground has a hole where a lift is. My free camera had made Roblox load the ground there, but not the lift. From a real player's place, 4,200 studs away and as high as a flyer gets, there is no hole (e417). At 2,560 studs the lift is loaded.

## 104. Far mechs with the uploaded box: passed

- Level 1: a bot is there as boxes in its color at 600 studs (e410) and 2,000 studs (e411). At 1,000 studs too, but half hidden behind my mech.
- The giant shows its body to its own pilot (e409).
- Level 10: the real mech, no box (e412).
- The box loads. The log has one line that names it, from a wrong test call of mine.

## 105. Crates on the iPhone 14: passed, one part skipped

- Sideways: crate in the picture, the grade's name and the part apart (e418, e419). Upright too (e420, e421, e422).
- Small remarks, look only:
  - Afterwards the prizes stand in front of the player's own pilot, so a dark part is hard to see (e418, e422).
  - Sideways, the list at the top right is 5 pixels too low for three lines. The last line is cut at its lower edge and scrolls (e418).
  - Sideways, the button OPEN 1 FOR A WEAPON PART loses its last word (e423).
- **Skipped:** Reduced Motion. My try to switch it on from a script hung, so I left it.

## 106. Music: passed, with one difference to the design doc

- `Arena` plays in the fight and stops about 2 seconds after its end. The hangar is silent.
- **Difference:** the doc says it plays "from the launch to the end of the fight". It starts at the launch, is silent for about 3 seconds in the shaft, and starts again with the fight. The code does that on purpose: "In the shaft, only the lift is heard."
- Slider Music: three presses on minus, 100 to 70, and the sound group went to 0.70. I put it back to 100.
- The new countdown loads on this PC. Whether it is through Roblox's review, I can't tell from here.

## 110, the Mechyard beside Dry Dock

30 s each in the fight, standing on the lift:

| | Level 10 | Level 1 |
|---|---|---|
| Mechyard | 60 frames a second, slowest 1% 28 ms | 60, 28 ms |
| Dry Dock | 59, 34 ms | 60, 32 ms |

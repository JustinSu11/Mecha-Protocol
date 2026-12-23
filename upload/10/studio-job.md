# Studio job 10: 42 plain parts of tiers 1 to 6, and two legs of tier 7 and up

A LOCAL copy only, one Studio window, newest dev. Never open the shared place, never publish. **Parts that pass by 10:05 PM San Diego time go into the shared place at 10:30 PM.** If time gets short, push what you have by then.

The parts come in three plugins, as soon as their meshes are up. I tell you when b and c are on this branch:

- `local10a.rbxmx`, ready now: WarlordReverseLeg and ColossusSkateLeg.
- `local10b.rbxmx`: the 24 legs, thrusters and hover stabilizers of tiers 1 to 6.
- `local10c.rbxmx`: the 18 wheels, tracks and hover pads of tiers 1 to 6.

**From 9:15 to 9:30 PM another window measures the speed of the game. Stop every playtest by 9:14 PM and leave Studio idle until 9:30 PM.**

Tiers 1 to 6 have no effect and no Full model: they must look like plain metal parts, with nothing glowing and nothing moving except wheels, belts, fans and joints.

1. Fresh playtest, wait 10 seconds. Put the parts on simple mechs, one tier per mech if that is quicker.
2. **First one of each tier, by day, close up, because nobody has seen these in Studio yet:** JunkReverseLeg, SalvageHoverStabilizer, StreetThruster, RiotReverseLeg, MilitarySkateLeg, SiegeThruster. In `local10c` the six tracks come first.
3. Then the rest: ReverseLeg, SkateLeg, Thruster, HoverStabilizer, Wheel and HoverPad of the six tiers.
4. WarlordReverseLeg and ColossusSkateLeg, with their effects.

| Type | What should happen |
| --- | --- |
| ReverseLeg, SkateLeg | Knee and ankle bend without holes and without pieces that hang in the air. Skate wheels turn |
| Track | The belt runs with the ground, no gaps between links, all four wheels turn |
| Wheel | Rolls with the ground, the arm stays still |
| HoverPad | The fan turns and shows from below |
| Thruster, HoverStabilizer | Sit right on the block, whole, no missing pieces |

One picture by day close up on a mech for each part: `upload/results/10/<ID>.jpg`. At the end run `check-models.luau` once on the server and once on a client, and copy every line that starts with LOOK.

`upload/results/10/results-10.md`: pass or what is wrong, one line each, and any red lines in the output. Push after step 2 and again at the end, and tell me both times. Keep the local copy.

# Studio job 10

Local copy only (`remakes10-test.rbxl`), code from `dev` at 923bc3c2. Nothing was published and the shared place stayed closed.

## Plugin a: 2 of 44 parts

Build: 4 models built, 0 failed.

- **WarlordReverseLeg: works, one thing to look at.** Stands and walks, knee and ankle bend, the chest, the coins and the glow stay on
  the thigh. While it walks, the black disc at the hip tilts with the thigh, so a wedge of air opens between the disc and the
  block above (`WarlordReverseLeg-walking.jpg`, less in `WarlordReverseLeg-hip.jpg`). I didn't compare this with other legs.
- **ColossusSkateLeg: pass.** Stands, walks and skates, knee and ankle bend, the ice, the frost and the glowing heart show. The boulder
  doesn't turn while walking and rolls while skating: 1 to 11 degrees in most steps of 0.05 seconds, at only 3 to 15 studs per second,
  because the mech was up against a pile of scrap. Not seen at full skating speed (85).

I switched skating on from the server in the running playtest. On this code the skate key is F; LeftShift crouches.

No red lines from the game in the output. The only messages were about data stores, which a local file can't reach.

Pictures of the two parts are by day: `<ID>.jpg`, `<ID>-walking.jpg`, `WarlordReverseLeg-hip.jpg`, `ColossusSkateLeg-skating.jpg`.

## Plugins b and c: not started

They weren't on the branch at 8:50 PM. Test mechs for all 42 parts are ready in the copy and pass the game's own build check, plus one
mech for each tier with its reverse leg, hover stabilizer and thruster. The old models of the 42 parts are moved aside in the copy.

## check-models

Not run yet. It comes at the end, when all parts are in.

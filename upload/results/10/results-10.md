# Studio job 10

Local copy only (`remakes10-test.rbxl`), code from `dev` at 923bc3c2. Nothing was published and the shared place stayed closed.

## Plugin a: 2 of 44 parts

Build: 4 models built, 0 failed.

- **WarlordReverseLeg: works, one thing to look at.** Stands and walks, knee and ankle bend, the chest, the coins and the glow stay on
  the thigh. While it walks, the black disc at the hip tilts with the thigh, so a wedge of air opens between the disc and the
  block above (`WarlordReverseLeg-walking.jpg`, less in `WarlordReverseLeg-hip.jpg`). The coordinator counts it as passed, because every
  leg does this.
- **ColossusSkateLeg: pass.** Stands, walks and skates, knee and ankle bend, the ice, the frost and the glowing heart show. The boulder
  doesn't turn while walking and rolls while skating: 1 to 11 degrees in most steps of 0.05 seconds, at only 3 to 15 studs per second,
  because the mech was up against a pile of scrap. Not seen at full skating speed (85).

I switched skating on from the server in the running playtest. On this code the skate key is F; LeftShift crouches.

No red lines from the game in the output. The only messages were about data stores, which a local file can't reach.

Pictures of the two parts are by day: `<ID>.jpg`, `<ID>-walking.jpg`, `WarlordReverseLeg-hip.jpg`, `ColossusSkateLeg-skating.jpg`.

## Plugin b: 24 built, 0 failed, 6 looked at so far

- **SalvageHoverStabilizer, StreetThruster, SiegeThruster: pass.** Whole, right on the block, nothing glows. The thrusters weren't fired.
- **JunkReverseLeg, RiotReverseLeg, MilitarySkateLeg: good standing still**, whole, nothing glows. Walking and the skate wheels are still to do.

Not looked at yet: the other 18 (the StreetHoverStabilizer, SiegeHoverStabilizer and some reverse legs only show at the edge of pictures).

## Plugin c: 18 built, 0 failed, 6 looked at so far

- **JunkTrack, SalvageTrack, StreetTrack, RiotTrack, MilitaryTrack, SiegeTrack: pass.** Driven on uneven ground. On each one all four
  wheels turn and all four belt pieces move, measured on one of the two tracks. No gaps between the links in the pictures, nothing glows.

On these test mechs the black strut between a track and the body goes through the body block next to it and comes out of its front (JunkTrack,
SalvageTrack, MilitaryTrack, less on StreetTrack and SiegeTrack). The game adds that strut, it isn't in the models.
I haven't checked if it also happens with the old tracks.

Not looked at yet: the six wheels and the six hover pads.

No plain part has a Full model. No red lines from the game in either playtest.

## check-models

Not run yet. It comes at the end, when all parts are in.

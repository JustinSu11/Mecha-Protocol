# Dry Dock round 3, eleven pictures in Studio, from memory (12-27)

As [JOB13.md](JOB13.md), with these differences:

- `MapLook_dry_dock` and `MapNew_dry_dock` on `tmp/dry-dock-8-pack` are new. Pictures go to `shots14/dry_dock-<name>.jpg`, first `lift20`, `place`, `air`.
- **One thing to find out in `lift8`:** stones hang in the sky at pixel (737, 242) and (752, 243) of 1600 x 900, in `lift28` something small stands on the ridge at (945, 205). After the picture of
  each, send rays through a small grid of pixels around them with `camera:ViewportPointToRay` and `workspace:Raycast` (the pixel scaled to the real viewport), and write the full name, position and
  size of what they hit to the log, for terrain the position and material. If nothing is hit, list the parts whose position projects within 25 pixels of there and that are between 500 and
  8,000 studs away.
- **Look for these:** the borders of the ground are frayed, without right-angled steps and without speckle far away. The tank cars in `place` have wheels and frames, and some have left the track. The
  mechs at the right of `lift16` are painted and stand in sand. In `air` the yards of the places are brown and the roads gray. No dark triangles on rocks.

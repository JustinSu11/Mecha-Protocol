# The hand-painted sample in Roblox (12-27, for after The Caldera's pictures)

Justin said the first hand-painted textures don't fit the object. This is the second try: every rock, stone and tank has a picture of its own, painted along its own
planes, and the ground has sand and earth against the rocks. It gets made from memory, so nothing is uploaded. It stands 60,000 studs away from the arena and changes
nothing there. All rules of JOB9.md stay: nothing saved, nothing published, never the shared place, and the window closes at the end.

1. Before you open the window for The Caldera, put `MapLook_paintfit.rbxmx` in as well, next to the others (and the two of step 7).
2. Take all of The Caldera's pictures first and push them.
3. Take The Caldera's `hero` picture once more or stay on it, so that its mechs still stand there (the sample copies one).
4. `workspace:SetAttribute("PaintFit", "build")`. Wait for `PAINTFIT OK build 1083 1` in the output. The last number is 1 if the mech came along. It can take a minute.
5. Set the attribute to `far`, `rock`, `tank` and `foot`, one after the other. After each `PAINTFIT OK <name>` take a picture of the middle in 16:9, 1600 x 900,
   and save it as `shots10/paintfit-<name>.jpg`.
6. `workspace:SetAttribute("PaintFit", "off")` takes it away again. Push the four pictures.
7. **Then the same paint on a whole map, Dry Dock.** Before you open that window, put `MapLook_dry_dock.rbxmx` and `MapPaint_dry_dock.rbxmx` in as well.
   `workspace:SetAttribute("MapLook", "dry_dock build")`, wait for its `OK`. Then `workspace:SetAttribute("MapPaint", "on")` and wait for `PAINT OK on: ...` (up to
   3 minutes). It gives every rock, dead mech and stack of cars its own painted picture and the ground painted tiles, from memory.
8. Take `hero`, `lift12`, `lift16`, `lift20`, `lift24`, `place`, `landmark` and `air` with `MapLook` as always and save them as `shots10/dry_dock-paint-<name>.jpg`. Push them. If a view brings
   unpainted rocks back, say so.
9. Close the window as always, take our plugins out and write `CLOSED10`.

If it says `PAINTFIT WRONG` or `PAINT WRONG`, copy the line into `shots10/paintfit.txt`, push it and go on. Don't repair it there.

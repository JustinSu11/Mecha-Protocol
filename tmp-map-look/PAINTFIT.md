# The hand-painted sample in Roblox (12-27, for after The Caldera's pictures)

Justin said the first hand-painted textures don't fit the object. This is the second try: every rock, stone and tank has a picture of its own, painted along its own
planes, and the ground has sand and earth against the rocks. It gets made from memory, so nothing is uploaded. It stands 60,000 studs away from the arena and changes
nothing there. All rules of JOB9.md stay: nothing saved, nothing published, never the shared place, and the window closes at the end.

1. Before you open the window for The Caldera, put `MapLook_paintfit.rbxmx` in as well, next to the others.
2. Take all of The Caldera's pictures first and push them.
3. Take The Caldera's `hero` picture once more or stay on it, so that its mechs still stand there (the sample copies one).
4. `workspace:SetAttribute("PaintFit", "build")`. Wait for `PAINTFIT OK build 1083 1` in the output. The last number is 1 if the mech came along. It can take a minute.
5. Set the attribute to `far`, `rock`, `tank` and `foot`, one after the other. After each `PAINTFIT OK <name>` take a picture of the middle in 16:9, 1600 x 900,
   and save it as `shots10/paintfit-<name>.jpg`.
6. `workspace:SetAttribute("PaintFit", "off")` takes it away again. Push the four pictures.

If it says `PAINTFIT WRONG`, copy the line into `shots10/paintfit.txt`, push it and go on. Don't repair it there.

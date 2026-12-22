# Studio job: the clock ram with its gears apart, branch tmp/ram-gears-upload

Justin's OK (typed 2026-12-22 04:26 UTC): "Upload the parts whose look I approved, now and later, plus the five fixed pictures for the arena and hangar. Swap out the old parts, save Dock 01 when it passes its test, and save it all in the shared place. Make a backup first and don't publish." Justin approved the ram plate at 11:17 UTC. The rules for uploading and for saving after a backup are in the settings since 14:12 UTC. If anything asks for permission or gets refused, STOP and report the exact step and wording. Never publish and never restore a version.

Only two models change: ForbiddenRamPlate2 and ForbiddenRamPlate2Full. The outer gears stand 0.3 studs further out, because their teeth cut into each other. Six meshes get uploaded (Secondary, Hardware and Detail of each model), the other six are on Roblox already.

1. Local copy with this branch's src: put in upload/MechaRamClock2.rbxmx and build the two models. Write every `MESH ...` line to upload/results-4/mesh-ids.txt on your branch and push it at once.
2. Up close from the front, and with the jaw and the dial hidden for a second look: the gears tick once a second and no tooth cuts into another gear, the small gears share an axle with the ones behind them, and the bolts sit in the middle of their gears. One picture of each, and 10 seconds of video.
3. If a tooth cuts in or a piece sits off its place, STOP and report. If not, go on.
4. Shared place: save a version named "Backup before the ram gears", swap only these two models in ReplicatedStorage.PartModels, save a version, open it fresh and check both have 6 meshes and the Full one its bones. Take the plugin out and close the places.
5. Report both version numbers.

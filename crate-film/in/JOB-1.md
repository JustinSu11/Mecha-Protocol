# Job 1: twelve still pictures (local copy only)

1. Put `ThemeStills.client.luau` into `StarterPlayer.StarterPlayerScripts.Client` of the local copy as a LocalScript named `ThemeStills` (in the source folder before `rojo build`, or by creating the script in Edit).
2. In Edit, run `setup.luau` with execute_luau. It copies the skies to ReplicatedStorage and turns streaming off, so the arena is there for the client.
3. Press Play with one player. Wait until the pilot stands at Dock01 or the dock it got (Output says `STILL loaded`). If the player got another dock than Dock01, that is fine.
4. For each name below, on the CLIENT: `workspace:SetAttribute("Still", name)`, wait until `workspace:GetAttribute("StillReady") == name`, take the picture of the 3D view with the GUI on it at 1920 x 1080, save it as `crate-film/out/<name>.jpg`:
   salvage1, salvage2, salvage3, salvage4, stars1, stars2, stars3, stars4, show1, show2, show3, show4
   Set graphics quality to the highest (level 21) for the pictures, if you can.
5. Commit and push all pictures AS SOON AS you have them, even if some failed, and send me: the branch, and every Output line that starts with `STILL` or is an error from ThemeStills, word for word. Don't fix my script yourself, except a plain typo that stops it from running (then say what you changed). Keep the playtest open and stay ready: I send a changed script within minutes. Next time it is quickest to replace the script's Source in Edit and press Play again.

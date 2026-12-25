# Does the outfit editor work in Roblox? (local copy only, about 25 minutes)

Code: this branch, `tmp/outfit-test`. It is PR 1400 (OUTFIT in the hangar, like Brookhaven's avatar editor) with a test in `tmp/outfit-test`. Nobody has seen it in Roblox yet.

**Rules**
- Your own window and your own local copy. Never open, change, save or publish the shared place. Upload nothing, change no game code, leave no plugin behind.
- **Buy nothing.** When Roblox's purchase window opens, take a picture and close it with its X or Cancel. The same for the window that asks to save the avatar. Never press Buy, Confirm or Save there, not even if it says it is a test.
- Before you open Studio: at least 20 GB free on C, at least 14 GB of memory free, at most one other Studio window open. If there is no room, look again every few minutes for up to 40 minutes, then tell me. If Justin is using the PC, wait. Stop Play below 5 GB of free memory. No frame rate is measured.
- If version 434 gets published while you work, make room: close your window and tell me how far you got.
- Studio was updated on December 24, so look its path up instead of using an old one. No lune tests on that PC.

**Getting ready**
1. New temporary folder. `git fetch origin tmp/outfit-test`, `git archive origin/tmp/outfit-test | tar -x -C <folder>/repo`. In `<folder>/repo`: `rojo build -o ../code.rbxl`, then `lune run tmp/outfit-test/place.luau ../map.rbxl ../code.rbxl ../outfit.rbxl`. `map.rbxl` is a copy of the newest local place with the hangar docks (the one the last test on this PC used). Write down which one.
2. Open `outfit.rbxl`, press Play as a PC. Wait for `OUTFITTEST ready`. Keep **every line that starts with OUTFITTEST and every red error or yellow warning that isn't Roblox's own**, with its time.

**The test that runs by itself (about 3 minutes)**
3. On foot at the dock, on the server's side: `workspace:SetAttribute("OutfitProbe", true)`. Leave the window alone until `OUTFITTEST RESULT`. It searches the Marketplace, wears one thing of every kind and prints ok or FAIL. If it breaks off, keep the error and go on.

**By hand, with real mouse input (PC)**
4. Press OUTFIT at the left edge. After 5 seconds a picture of the whole game view, 1600 wide. Does the figure stand in the middle, whole and lit, and do the cards have pictures?
5. Put on: a hat, then under Clothes a jacket and pants from SHIRTS, JACKETS and PANTS, then a body from Body, BODIES. A picture after each. **Do the layered clothes sit on the figure the way they sit on the real pilot?** Look at that closely: they may be missing, float beside it or keep their unfitted shape.
6. ANIMATIONS, press a pack. Three pictures 2.5 seconds apart. Does the figure move, and through different moves?
7. Drag the figure to turn it. Scroll the cards down until a second page loads. Type `hard hat` in the search and press Enter. A picture of the result.
8. Press a green price in the list at the left, then BUY ALL. Does Roblox's window open each time, with the right things? A picture of each, then close it without buying.
9. SAVED: SAVE THIS ONE, SHOW MY CODE, then RESET, then type that code and WEAR. Then SAVE TO MY ROBLOX AVATAR: a picture of Roblox's window, then cancel it. Then press the X on the saved outfit twice.
10. Close the window. A picture of the real pilot in the hangar. Walk a few steps, then climb into the mech at the rig: does the pilot sit or stand right in it, and do the clothes stay on? A picture.
11. Stop Play.

**Phone (pick a small iPhone in the emulator BEFORE Play)**
12. Sideways: open the menu, press OUTFIT, a picture. Put on one thing, open SAVED, a picture. Upright: the same two pictures. Is anything cut off, on top of something else, or too small to press?

**Controller, if time is left**
13. On a PC again, with virtual gamepad input: D-pad left, go to OUTFIT, A. Move over the cards with the left stick, A puts one on, RB goes to the next tab, B closes. Say where it gets stuck.

At the end close only your window. Push all lines as `lines.txt` and the pictures as `.jpg` to `tmp-outfit-test/` on a new branch `tmp/outfit-test-result`, with no names of people, IDs of players or tokens. Answer with the FAIL lines and red errors first, then what looked wrong in the pictures, then what you skipped. If something of the test itself breaks, fix it in your folder, say what you changed and go on. Don't fix the game. No pull request.

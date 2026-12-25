# Does a finished purchase work in the outfit editor? (local copy only, about 15 minutes)

Code: this branch, `tmp/outfit-test`. It is PR 1400 (OUTFIT in the hangar) with a small test. The first try (JOB.md) went well. Nobody has finished a purchase yet, and a few fixes from the first try were never seen in Roblox.

**Rules**
- Your own window and your own local copy. Never open, change, save or publish the shared place. Upload nothing, change no game code, leave no plugin behind.
- **Only free things.** You may press the last button in Roblox's purchase window only when ALL three are true: every thing in it is free, the total is 0 Robux, and the window itself says that it is a test purchase and the account isn't charged. If one is missing, or anything offers to buy Robux, take a picture, close the window and tell me. Never type a password or payment data. Don't press SAVE TO MY ROBLOX AVATAR at all.
- Before you open Studio: at least 20 GB free on C, at least 14 GB of memory free, at most one other Studio window open. If there is no room, look again every few minutes for up to 40 minutes, then tell me. If somebody is using the PC, wait. Stop Play below 5 GB of free memory.
- If version 434 gets published while you work, make room: close your window and tell me how far you got.
- Look up Studio's path, it changes with updates. No lune tests on that PC.

**Getting ready**
1. New temporary folder. `git fetch origin tmp/outfit-test`, `git archive origin/tmp/outfit-test | tar -x -C <folder>/repo`. In `<folder>/repo`: `rojo build -o ../code.rbxl`, then `lune run tmp/outfit-test/place.luau ../map.rbxl ../code.rbxl ../outfit.rbxl`. `map.rbxl` is the same local place as in the first try.
2. Open `outfit.rbxl`, press Play as a PC. Wait for `OUTFITTEST ready`. Keep every line that starts with OUTFITTEST and every red error that isn't Roblox's own.

**The purchase (PC, real mouse input)**
3. OUTFIT at the left edge, Accessories, order "Low price". Put on one free hat or other accessory whose line at the left says "Free" and not "Yours". Press that "Free". A picture of Roblox's window. If the three rules hold, finish it.
4. Look at the line at the left at once, and again after a minute: does it say "Yours"? A picture. Keep the lines "result:" and "Roblox says they own".
5. Put on two or three more free things the account doesn't have, best one of them a bundle (Body or Animations, "Low price"). The button at the bottom left must say GET ALL. Press it, picture, finish it under the same three rules. Do all lines say "Yours" and the button "ALL YOURS"? A picture.
6. Now put on one thing that costs Robux, press BUY ALL and close Roblox's window with its X or Cancel. The line must keep its price and the button must still say BUY ALL.

**The fixes nobody has seen (PC, then phone)**
7. Search `hard hat`: do real hard hats come first (order "Best match")? Are long names on two lines? Press through all tabs: is the picked one white and does none stay gray? One picture.
8. SAVED: save an outfit, then press the X on it twice. Is it gone?
9. Stop Play. Pick a small iPhone in the emulator BEFORE you press Play, hold it upright. Open the menu, OUTFIT, put one thing on. A picture. Is anything cut off or on top of something else?

At the end close only your window. Push all lines as `lines.txt` and the pictures as `.jpg` to `tmp-outfit-test/` on a new branch `tmp/outfit-test-result-2`, with no names of people, IDs of players or tokens in lines or pictures. Answer with the FAIL lines and red errors first, then what each of steps 3 to 9 showed, then what you skipped. If something of the test itself breaks, fix it in your folder, say what you changed and go on. Don't fix the game. No pull request.

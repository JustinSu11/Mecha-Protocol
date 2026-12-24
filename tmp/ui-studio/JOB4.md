# Third Studio try of the new screens

Draft PR 1327, branch `feat/ui-like-the-artifact`. This branch (`tmp/ui-studio-try`) is that branch plus this folder. Justin asked on 2026-12-24 for the game's screens to "look like the artifact you showed with colors and design": the pictures in `docs/screens/colors/` are what Justin picked, and those in `docs/screens/game/` are what the game should draw. Your second try found seven things. They are fixed, and this try says whether that is true, plus the screens you had no time for.

## Rules

- **A local copy only.** Never open, save or publish the shared place, and upload nothing. Seven icons are missing on purpose, and words or a model stand in their place.
- Build this branch anew with rojo in a temporary folder of your own, swap its scripts into a copy of the newest local map file as in the last tries, and open it with `open_place`.
- Before opening Studio: drive C at least 20 GB free, the PC at least 10 GB of free memory, at most one other Studio window. Otherwise don't open it and tell me. Look at the free memory once in between: under 6 GB, push the report, close your window and tell me. Only your own window. Run no lune tests.
- Don't touch the checked out branch in `D:\projects\Mecha-Protocol`, and don't edit the game's code. If something is refused, write it down and go on.
- **25 minutes from opening the window, then close it,** finished or not. No frame rate tests. Push the report after part 2 and at the end.
- **Start play anew on every device.** Changing the emulator during play keeps the sizes of the first device.
- Run `check.luau` (beside this file, on the client) on every screen you take a picture of. New in it: `OVERLAP` for words that lie on other words, and `ROOMY` for boxes much bigger than what is in them. A line can be harmless, so look at the picture first.

## 1. PC, 1280x720: build like a new player (4 minutes)

Take every part off but one cube, or start with a mech of a single cube. Turn MIRROR on: the wall of light goes through the cube. Then with one click each: a cube on its right side (both sides get one), a cube on top, a cube on top of that, a track (Dozer Tread) under the first cube, a leg (Crane Leg) under the right cube. Expected: an upside down T of five cubes, the track in its middle and two legs, one on each side. Count the parts after each click.

- Point at a place where a part can't go and click: the line that says why is light red.
- Take the legs and the track off again and press EXIT: the question says what the mech lacks, and offers KEEP BUILDING and LEAVE WITHOUT SAVING, but no saving.

## 2. 1920x1080, then a TV (1920x1080, display size Large) (6 minutes)

On both: a part's page in the shop (BUY and SELL in view, no half-empty box), Parts, Crates, the hangar beside the rig, the builder with the parts open, a fight with an ability on the mech, and the results. A picture and the checker for each. Boxes must end 8 to 20 pixels under their last line, not further down.

## 3. iPhone 17 Pro on its side (6 minutes)

- Hangar: the level doesn't touch the headline.
- Builder: drag the view and let go **over a button** such as CENTER, then tap a cube twice with a part in hand: it goes on. Do it three times. Pinch once, then two taps again.
- The same T with a track and two mirrored legs as in part 1, two taps for each part. Add a gun, SAVE, EXIT, open the builder again: every part is still there.
- Shop: Featured, Parts and a part's page. A fight.

## 4. The other phones and the iPad (6 minutes)

iPhone upright, Galaxy A06 on its side, iPad on its side and upright: hangar, shop Parts, builder with the parts open, and on the A06 a fight. A picture and the checker, no more.

## 5. If time is left

- Spotting with the mech under a real crane or roof, with an enemy in plain sight under the crosshair: a red tag or "Nobody spotted", never silence. The camera stays below the roof.
- Point at a crate card with "x3" on it: the tag stays white with dark letters.
- Parts window, Clan, Stats, Titles, Travel and the card after being destroyed, at 1280x720.
- Walk away from CLIMB IN: it goes. With a controller as the last input it names the controller's button.

## Report

On your own branch `claude/project-thread-v3wdhi`: a new `report4.md` (a table: step, result, numbers) and `pictures4/` as JPG, at most 1280 wide, upright ones at full height. No account ids or names of real people. Then answer with the commit, the worst five things, and whether your window is closed and when.

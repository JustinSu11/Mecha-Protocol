# New screens: last Studio try

Branch `tmp/ui-studio-try` at b18ac1516, tested 2026-12-24 in a local copy, one player, tester kit. My window was open from 16:28:15 to 16:48:54 UTC. Nothing was uploaded, saved to Roblox or published. No frame rate was measured. Free memory was 18 to 27 GB. Pictures are in `pictures4/`, with the account name painted over.

## The five worst

1. **Upright iPhone: the headline runs off the right edge** (40). "DRIVE INTO AN AIRLOCK TO FIGHT" starts at 179 and is 233 wide, on a screen 401 wide, so about 11 px are lost.
2. **TV: SELL on a part's page is still cut off** (22). BUY is in view. SELL runs from 866 to 935, and the panel ends around 914. The player has to scroll.
3. **The SEASON tab covers the "S" of SCRAP** in the shop on the iPhone on its side, the Galaxy A06 and the upright iPad (36, 37, 44, 51). The checker doesn't report it.
4. **Upright iPhone: BUILD doesn't show while you stand at the console** (42b). The console's prompt was 6 studs away with a reach of 10, but its point was just off the left of the screen. After one drag of the view it showed (42c). Seen in 2 of 2 starts.
5. **iPhone builder: the view goes black if you drag until you look straight up from below** (33). Only the buttons stay. Dragging back brings the mech back. I didn't look up the cause.

## The finds of the second try

The brief said seven but didn't list them, so here are all I had written down.

| Find | Now |
|---|---|
| BUY and SELL pushed out of view | **Gone at 1080p** (12). **On the TV half gone:** BUY is in view, SELL is cut (22) |
| Spotting silent under a low roof | **Not settled.** See step 5 |
| iPhone: LEVEL 41 over the headline | **Gone** (30b) |
| iPhone: taps dead after dragging the view | **Gone.** 3 of 3 drags let go over CENTER, then two taps placed a cube each time. Also after a pinch |
| T gone after SAVE and EXIT | **Gone.** A finished mech of 9 parts came back whole (35). An unfinished one now gets a question at EXIT (04) |
| Refused place in yellow | **Gone.** Light red, 255,163,165 (03) |
| Track half a cell off the middle | **Gone**, on PC and iPhone |
| TV: FEATURED outlined while PARTS was open | **Not seen again** (21, 22) |
| iPhone: POWER without its limit | **Gone on the iPhone** ("5 / 2,500", 31). **Still so on the Galaxy A06**, which shows only "460" (45) |
| Season: premium row cut off. Extras: starter pack fills 70% | Not looked at |

## Steps

| Step | Result | Numbers |
|---|---|---|
| 1. PC 1280x720, build | **Pass** | MIRROR on: T of five cubes from 3 clicks, track 1 click, two legs 1 click, 8 parts. Refused leg: "Another part is in the way" in light red |
| 1. EXIT without legs and track | **Pass** | "This mech can't be saved yet. A mech needs a movement part. If you leave now, the changes are lost." KEEP BUILDING and LEAVE WITHOUT SAVING, no saving offered (04) |
| 2. 1920x1080 | **Pass, one box too tall** | Hangar, Parts, part page, Crates: 0 finds. BUY 692 to 782 and SELL 797 to 863, screen ends at 1021. Builder, fight and results: see "Checker" |
| 2. TV, display size Large | **Mostly** | Hangar, Parts, part page, Crates, results: 0 finds. SELL cut, see above. **The builder with the parts open was not seen:** my click on PARTS didn't open the list (24) |
| 3. iPhone on its side, builder | **Pass** | T, gun, track and two mirrored legs, two taps each. Saved, left, reopened: 9 of 9 parts |
| 3. iPhone, shop and fight | **Mostly** | Featured, Parts, part page: 0 finds. On the part page BUY is under the fold, at 421 on a screen that ends at 323, so it needs a scroll (38) |
| 4. iPhone upright | **Two finds** | Numbers 1 and 4 above. Shop and builder are fine (41, 42d) |
| 4. Galaxy A06 | **Mostly** | Hangar and shop: 0 finds. SCRAP covered, POWER without its limit. Fight fine (46) |
| 4. iPad, both ways | **Mostly** | Hangar and shop: 0 finds. SCRAP covered when upright (51) |
| 5. Crate card with "x50" under the mouse | **Pass** | The tag stays white with dark letters (64) |
| 5. Walking away from CLIMB IN | **Pass** | It goes |
| 5. Prompt with a controller | **Fail in the emulator** | On the TV the game says the input is a gamepad, but the prompt says TAP (20, 26b). No real controller was tried |
| 5. Windows at 1280x720 | **Mostly** | Parts, Clan, Stats and Travel look right (60 to 63). DEAD STOP and DRAGONSTORM had no picture yet in Parts; I didn't wait to see if they load |
| 5. Spotting under a real crane or roof | **Not settled** | Below |

**Spotting.** I never got a valid run under a real roof. The first time my mech fell through the ground, and the second time it was stuck in a hill, so I throw both out. A test roof failed too, because the mech didn't move there. What I can say: with a hill between me and the enemy, 5 of 5 presses said "Nobody spotted" and none was silent (66).

## Boxes

Asked: 8 to 20 px under the last line. Measured by eye from the pictures, in screen pixels.

- YOUR MECH in the builder ends about 70 px under "Ready to fight" at 1080p and on the TV (14, 24).
- The text box on the part page ends about 30 px under its last line at 1080p and 35 on the TV (12, 22).

## Checker

- CUT on the builder's slot numbers and counts ("1", "FREE", "40"), and on "100%" at the crosshair. They look whole in the pictures.
- OVERLAP at 1080p between VICTORY! and the line under it, 163 x 20. In the picture they are close but don't touch (16).
- DOTS on long part names in the builder and in Parts, on labels in Clan (4 finds) and Stats (16 finds). The Clan and Stats labels look whole in the pictures.
- UNDER ROBLOX on PARTS, PAINT and REMOVE in the phone and upright builders.
- It missed SCRAP under SEASON.

## Also seen

- The builder still stands on an open grid under a plain sky. The design picture has the hangar behind it.
- On the TV, ADMIN covers the "D-pad, Menu" hint (20). Only admins have that button.

## Not done

- Builder with the parts open on the TV.
- Titles, and the card after being destroyed.
- Season and Extras.
- Spotting under a real roof, and whether the camera stays below it.
- The report was due once after step 2 as well. I pushed it only at the end, to use the window's time for testing.

## Limits of this test

- Touch was simulated, not a real phone.
- For the fights I put the mech into the airlock from the server and skipped the wait.
- The first TV fight had the builder still open over it, because my click on EXIT didn't register. I threw it out and repeated it from a fresh start (25b, 26b).

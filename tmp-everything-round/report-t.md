# Section P, third part: the phones (looks 85, 87, 91, 93, 96, and 97 at graphics level 1)

2026-12-27, 11:36 to 12:01 UTC. Code aa00e08f on the local copy `everything-p-test.rbxl`, Studio's device emulator. Nothing was uploaded, published, saved or bought.
Free memory: 28.7 GB before, 13.5 to 13.6 GB in Play, 28.7 GB after closing. No red error from the game in the whole Studio log.
Pictures with the player's name tag stay out.

| Look | Device | Result |
|---|---|---|
| 85 fight buttons | iPhone 14, Galaxy A06 | passed |
| 87 after a lost fight | iPhone 14, Galaxy A06 | passed |
| 91 signs | iPhone 14, Galaxy A06 | weapons free, two finds (1 fixed in d4b49f13, 1 open) |
| 93 crate offers | Galaxy A06, iPhone 7 upright | names and ribbons right, BEST missing (fixed in d4b49f13) |
| 96 missing parts | Galaxy A06 | passed |
| 97 ground on the way | Galaxy A06, level 1 | passed |

The two fixes in d4b49f13 are not yet looked at in the game.

## Finds

1. **BEST is missing on the best offer (every device).** A player sees an empty green strip on 10 CRATES. The Crates screen has `ZIndexBehavior` Global, the strip ZIndex 4, its text 1. With the text's ZIndex
   at 6 the word shows whole. `src/client/OfferCard.luau`, line 173. Pictures e345 (without) and e346 (with my test change). The iPhone 7 picture e347 shows BEST only because of that test change.
   To see it: shop, CRATES, Rustbox, scroll to the end.
2. **Signs go under the closing warning and KNOCKED OVER.** Up to 140 x 29 pixels of a sign are covered. `PIECES` in `src/client/SiteBeams.luau` didn't list them. Pictures e335 and e336.
3. **Open: signs come close to the crosshair.** 35 to 37 pixels on the iPhone 14 and 38 to 48 on the Galaxy A06, measured from the crosshair's middle to the sign's edge. A thumb is about 44 to 48. On the iPhone 14
   a sign can also lie on the reload number beside the crosshair (CONTAINERS on "100%"). `CLEAR, AIM = 8, 0.04` in `src/shared/SiteBeams.luau`, line 51. Picture e333 (ANTENNAS right above the crosshair).
4. **Small, open: CLIMB IN shows behind the reward window.** After a match with a reward, CLIMB IN is already there behind the window, and on the iPhone 14 it overlaps NICE! by 106 x 4 pixels.
5. **Small: on the Galaxy A06 two of six weapons have no name** under their picture (machine gun and scattergun), because the name doesn't fit. That is what `WeaponBar.luau`, line 300, wants. The picked one always
   has its name. Pictures e338 and e339.
6. **Only testers see this: ADMIN covers part of the closing warning.** Pictures e336 and e341.
7. The short flashes of a sign (0.01 to 0.13 s) are known and stay.

## Looks

- **85.** In the mech on its lift and in the hangar: no FIRE, SPOT or ability button. In the fight they are there and don't touch each other, and after the match they are gone. FIRE held through the end of a match (Galaxy A06):
  the button goes away although the finger is still down, and in the next fight FIRE is bright, the gun stays at 100% and nothing shoots (e356, e357). An earlier try on the iPhone 14 missed the button by 47 pixels and doesn't count.
  The yard on foot wasn't visited separately.
- **87.** iPhone 14 with six kinds of weapons, Galaxy A06 with six and with three. WRECKED BY and the results show without CLIMB IN. It comes back 0.2 to 0.3 s after the results close (e337, e340).
- **91.** One slow turn level and one aiming 28 degrees up, on both phones with three and six kinds. No sign behind the weapons except for 1 to 2 single frames of about 1,400 on the iPhone 14.
- **93.** GOOD, BETTER and 10 CRATES are whole on both phones, and the green ribbon starts below the name. Prices and ribbons came in a moment after the first scroll. No purchase window was opened.
- **96.** MISSING PARTS shows, goes with PARTS, comes back, goes with PAINT, comes back, and unfolds without covering anything (e348 to e351).
- **97.** From the lift at x 18,300, z -3,200 to x 17,533, z -2,654, and on to the west edge at x 8,600, by the thumbstick at about 350 studs a second. 853 checks with 113 rays each within 480 studs. The only rays without
  ground were 9 places outside the map's west edge, where the real map has none either. 50 to 59 frames a second on this PC, which says nothing about a real phone (e352 to e355).

## What came from my test tools, not from the game

- The car stood still at first: with a keyboard the mech only follows the view after real mouse movement. With a finger on the stick it drove at once.
- Late in the drive the view froze, because the capture tool reset the camera while my helper was turning it (log 11:57:20). The ground measurement goes by the mech, not by the view.

## Not looked at

- Watching rivals after your own mech is destroyed (86): needs a second player.
- All of this ran in the emulator, not on a real phone.

# Look 99: the five phone fixes, and one new find

2026-12-27, 12:29 to 12:39 UTC. Code cf287f76 on the local copy `everything-p-test.rbxl`, Studio's device emulator, iPhone 14 and Galaxy A06 on their side, a mech with six kinds of weapons, one match on each.
Nothing was uploaded, published, saved or bought. Free memory: 28.0 GB before, 15.5 GB in Play, 28.1 GB after closing. No red error from the game in the Studio log.
The name tag is cut off the hangar pictures.

| Fix | iPhone 14 | Galaxy A06 |
|---|---|---|
| BEST on the best crate offer | shows whole (e362) | shows whole (e363) |
| No sign behind the closing warning | none in 1,875 frames with the warning | none in 1,577 frames |
| No sign behind KNOCKED OVER | not measured | none in 984 frames |
| No sign closer than 48 pixels to the crosshair's middle | nearest 48.7 | nearest 55.0 |
| No sign on the energy number | none | none |
| CLIMB IN only after the reward | never together, back 0.02 s after closing (e360, e361) | never together (e367), its return wasn't timed |
| ADMIN clear of the closing warning | clear (e358, e359) | clear of the warning, but see the find |

## New find: on the Galaxy A06 KNOCKED OVER lies under the red warning, and ADMIN on GET UP

- **What a player sees:** a mech that lies on its side outside the arena shows both plates. The red warning covers the left 38 pixels of KNOCKED OVER, and 11 of GET UP's 110 pixels. For testers ADMIN also covers
  91 x 21 pixels of GET UP. Picture e365. Roblox's jump button also gets the mech up, and it stays free.
- **Where:** warning x 71 to 308, y 71 to 155. KNOCKED OVER x 270 to 434, y 76 to 164. GET UP x 297 to 407, y 115 to 159. ADMIN x 316 to 412, y 138 to 182. On the iPhone 14 there is no overlap (e366).
- **Cause:** `place()` in `src/client/TipPrompt.luau`, line 29, only knows the weapon row and the match lines, and `CloseWarning.luau`, line 179, only avoids those two and the touch buttons, so neither knows the other. ADMIN's list in
  `src/client/AdminScreen.luau` has no TipPrompt.
- **How to see it again:** Galaxy A06, six kinds of weapons, outside the arena, the attribute `TipWait` of the own mech held at 0 on the client.

## How far this goes

- KNOCKED OVER was forced by that attribute, because the mech didn't stay down when I tipped it. The plate's place is the game's own.
- A sign lay behind a line of the kill list for 3 frames on the iPhone 14 and 2 frames on the Galaxy A06.
- None of the alerts came up during the two matches, so signs beside alerts are not checked in the game.
- The emulator is not a real phone.

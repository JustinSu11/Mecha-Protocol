# Results of the melee and cloak playtest, 2026-12-24

Local copies only. Commits: see `commits.txt`. Map: a copy of `alpha-20261222/alpha-test44.rbxl` (783 part models, arms with `Upper`, `Fore` and `Hand`).

## 1. The look
- All 18 models built from the uploaded IDs, 0 failed. No red errors.
- One change to the test: the shimmer is measured from the player's own armed mech, which stood 4,000 studs below the row. For the pictures at 150 and 450 studs, that mech was set to not armed on the client, so the camera counts. The `Huge` and `Lopsided` pictures and the first list run were taken before that change, so they can't show a shimmer.
- `strip-huge-cloaking.jpg` has the milliseconds since cloaking began.

## 3. As a player
Buzzsaw with a cloaking part, copied from the archive with real clicks, in a match of 4 bot squads. No red errors in either of the two matches.

How it was driven: W held, and a script turned the camera to the bot by at most 180 degrees a second, which is steadier than a hand. God mode was on against the first two bots and off for everything else. The bots also fight each other. Because of tool delays, W was let go for about 9 s in the first chase and 10 s in the second, so those two spans look worse than they are.

**3.1 Cloaking far away.** Your own mech turns see-through (`play/own-cloaked.jpg`). The dial counts down the seconds that are left, then the 10 s of waiting (`play/own-dial-waiting.jpg`). It lasted 13.9 s with the energy the mech had, and 15.5 s with full energy. Energy arcs can't be made out in the pictures.

**3.2 Cloaked approach** (`play/strip-cloaked-approach.jpg`). I cloaked three times near the same bot, and it didn't fire once during any of them. Before the second it was firing every 1.5 s and stopped right away. The first two approaches got stuck on scrap 390 and 200 studs away. The third reached the bot. The cloak ended in the same tick as the first damage. Buzzsaw cut and rammed at that moment, so the test can't say which of the two ended it. The bot aimed again 1.6 s later and fired after 4.0 s, and was destroyed 4.9 s after the first hit.

**3.2 Can a player stay on an enemy with Buzzsaw?** Partly. On open ground it comes back quickly. The scrap in the arena stops it far more often than the enemy does.

| Bot | First to last hit | Time with a cut in the last half second | Slid past | Damage |
|---|---|---|---|---|
| Scrappy Otter, legs | 22.5 s (W let go for about 9 s) | 8.2 s | 1 | 1,468 |
| Crooked Bucket, wheels | 23.1 s (W let go for about 10 s) | 4.9 s | 1 | 1,007 |
| Greasy Magpie, legs, after the cloaked approach | 4.5 s, until it was destroyed | 3.3 s | 0 | 941 |

"Slid past" counts each time the enemy was within 130 studs and more than 45 degrees off the front.
- **Why it slides past:** it drives along the enemy's side. `play/strip-slide-car.jpg` shows it: the blades hit a corner of the car, the car drives across to the right, and Buzzsaw carries on straight ahead at 70 to 100 studs a second. It was back on the car 1.1 s later. Against the walker (`play/strip-slide-walker.jpg`) it ended up beside a stack of scrap and needed about 2.4 s. At 110 studs a second and a turning speed of 2, it needs a circle about 55 studs in radius (worked out, not measured).
- **Bounce:** the first ram into the walker at 98 studs a second dealt 256, and Buzzsaw moved away again.
- **As fast as the enemy:** the car also drives 110, so after one contact Buzzsaw followed 2.5 s right behind it without a cut.
- **Few cuts:** on the walker it made 2 to 4 cuts a second, so few of the 8 blades seem to touch at once.
- **Stuck on scrap:** with W held it stood still for about 7, 29, 14 and 9 s on terrain or scrap. It got away by backing up, or when the target moved. That cost more time than sliding past.
- In some stretches your own mech is not in the picture although it isn't cloaked (`play/stuck.jpg`). The cause isn't clear. It may be the camera script of this test.

**3.3 Does the mech show again?** Yes, both times. After the hit it was solid within 0.4 s (`play/first-cut-shows.jpg`). A match ended while cloaked: 0.6 s later the mech stood in the hangar, and all 213 visible pieces were fully solid (`play/strip-end-while-cloaked.jpg`).
See-through parts: the crosshair was held on the cloaking part and then on a blade, 10 s each. All their pieces stayed see-through in every one of about 600 frames each, and nothing popped back (`play/see-through-cloak-part.jpg`).

**3.4 iPhone 17 Pro, sideways** (`play/phone.jpg`, `play/phone-cloaked.jpg`). The Cloak button is there, above Boost and Repair. While cloaked, the button doesn't change: the seconds only stand in small green text at the top left. The FIRE button also shows, although this mech has no gun. Tapping Cloak could not be tested: the button only takes real touches and the test tool sends mouse clicks.

## 2. The duels, normal speed
All 40 ran, every line is in `duels-normal.txt`. No red errors on the server or the client.

| Melee mech | Won | Lost | Nobody after 100 s |
|---|---|---|---|
| Buzzsaw | 6 | 2 | 2 |
| Buzzsaw with a cloak | 8 | 1 | 1 |
| Gorilla | 0 | 9 | 1 |
| Gorilla with a cloak | 2 | 7 | 1 |

- Buzzsaw loses mostly against `lopsided`. With the cloak it lands its first hit at 13.1 to 13.5 s with 100% of itself left, every time.
- Gorilla never landed a hit in 3 of its 10 duels (`guns` runs 2 and 3, `lopsided` run 1), and it always ends with no energy.
- Gorilla's cloak runs out before it arrives: in every duel it showed again after about 15.6 s, 244 to 253 studs away.
- `duels/gorilla.jpg`: the arms hang from the shoulders. `duels/buzzsaw.jpg`: cutting. `duels/buzzsaw-wedged.jpg`: against the big mech Buzzsaw can end up inside it and stand there, seen for about 5 s in one duel.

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
**The first run doesn't count** (`duels-normal-thin-walls.txt`). Mechs got through the invisible walls and the 20-stud floor of the test. In a fast run with the same floor, 9 of 22 tracked mechs fell. I changed only `test.server.luau` in my folder (`test.server.changed.luau` here): the floor is 400 studs thick, the walls 90 thick and 600 high, and a duel ends as FELL if a mech still gets out. A mech that counts as FELL can also be one that was squeezed deep into a wall.

Second run: all 40 ran, every line is in `duels-normal.txt`. No red errors in the server output. I didn't read the client output in this run.

| Melee mech | Won | Lost | Nobody after 100 s | Left the floor |
|---|---|---|---|---|
| Buzzsaw | 8 | 0 | 1 | 1 |
| Buzzsaw with a cloak | 9 | 0 | 1 | 0 |
| Gorilla | 0 | 7 | 0 | 3 |
| Gorilla with a cloak | 1 | 8 | 1 | 0 |

- With the cloak Buzzsaw lands its first hit at 13.2 to 13.5 s with 100% of itself left, every time. Without it: 11.8 to 13.0 s with 80 to 100%.
- Gorilla's cloak runs out before it arrives: after about 15.6 s, 242 to 265 studs away. Its first hit comes at 17.5 to 21.2 s.
- Gorilla without a cloak never landed a hit in 2 of its 10 duels. Every Gorilla ran out of energy.
- `duels/gorilla.jpg`: the arms hang from the shoulders. `duels/buzzsaw.jpg`: cutting. `duels/buzzsaw-wedged.jpg`: against the big mech Buzzsaw can end up inside it and stand there, seen for about 5 s in one duel. These pictures are from the first run.

## 2b. The duels, fast version
All 40 ran on the same changed floor, every line is in `duels-fast.txt`. No red errors in the server output, client output not read.

| Melee mech | Won | Lost | Nobody after 100 s | Left the floor |
|---|---|---|---|---|
| Buzzsaw | 7 | 2 | 0 | 1 |
| Buzzsaw with a cloak | 7 | 2 | 1 | 0 |
| Gorilla | 2 | 4 | 0 | 4 |
| Gorilla with a cloak | 1 | 3 | 1 | 5 |

- **Gorilla's fast numbers are weak evidence:** 9 of its 20 duels ended because the other mech left the floor. I don't know whether Gorilla knocks it out or the test's walls still let it through. In the normal run that happened in 3 of 20. One Buzzsaw left the floor in each run.
- The one win of Gorilla with a cloak (guns, run 2) shows 0% left on both sides, so it is close to a draw.
- First hit: Buzzsaw 4.7 to 5.5 s, with a cloak 5.5 to 5.8 s, Gorilla 6.5 to 7.2 s, with a cloak 7.3 to 7.7 s.
- Gorilla's cloak now lasts until it arrives: the first time it is seen again is 69 to 117 studs away, against 242 to 253 at normal speed.
- With 10 duels for each mech and 2 or 3 for each opponent, a difference of one or two wins says nothing.

## 4. The two look fixes (JOB2, code 12bb614)
Pictures in `fix/`.

- **Shimmer:** at 150 studs the legs are fainter than before, but still easier to see than the body, because of their fine detail. The same at 60 studs. `Huge` at 150 studs: body and legs about equally faint. One small round piece on the left of its body is clearly darker than the rest (`fix-huge-150-after2.jpg`). I didn't find out which piece.
- **Extinction, `GLOWS`:** 0.8, 0.5 and 0.2 look almost the same. At 0.2 I read the value in the running game: 15 `Aura` and 6 `Edge` beams had it, so it does arrive. 0.2 is closest by a hair, its green is a little deeper from one side. The particles move, so part of that can be timing.
- **What is still different from the approved picture** is not that number: there a thick black and green band lies round the hem. In the game it is thin black ribbons and grey smoke with no green to see, and the light above the part is pale against the bright sky.

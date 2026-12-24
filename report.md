# Blue and red mech tags: Studio test

PR 1249, branch `fix/no-mech-outlines` at 431a5e7d, tested 2026-12-24 in a local copy of the place, one player, four test mechs. No game code was changed.

Danny and Mira_K are squadmates. bolt_grinder and Kestrel_09 are enemies.

| Test | Result | Measured |
|---|---|---|
| A. No errors | PASS | Nothing from our tag or spot scripts. Other lines are listed below |
| B. Blue tags | PASS | Both squadmates have name, Power bar and open arrow. Enemies and own mech have no tag. No outlines on any mech. `b-blue-tags.jpg` |
| C. Tag through a hill | PASS | Danny about 1,700 studs ahead, fully hidden, tag visible. `c-f-tags-behind-hills.jpg` |
| D. Q on an enemy | PASS, see finding 1 | Real Q key. Red tag after 249 ms, gone after 15.000 s. Kestrel_09 had none. `d-red-tag.jpg` |
| E. Q on the sky | PASS | "Nobody spotted, 5 s" after 77 to 91 ms. The dial counts 5 to 1 and fills. Q at 4.7 s was ignored, and worked again after 5 s. Two presses on an enemy: no wait. `e-nobody-spotted.jpg` |
| F. Spotted enemy behind a hill | PASS | The tag stays. Q with the hill between: not spotted, 5 s wait |
| G. Tag position | PASS | 4 to 5 px above the top with the mech 80, 300, 1,000 and 3,000 studs away. Top off the screen: the tag comes down onto the mech and stays below the match lines (a test plate stood in for them). Walking mech, 594 frames: at most 1 px per step, 2 reversals. `g-*.jpg` |
| H. Huge and lopsided | PASS in the open, see finding 2 | Wall 120x120x60 (156 parts), lopsided 111x120x60 (194 parts). Q worked on 9 of 9 points, corners included. While turning, the tag stayed within 7 px sideways. `h-*.jpg` |
| I. Three mechs together | PASS | Lined up: tags stack with 2 px gaps. Side by side: no overlap. `i-*.jpg` |
| J. Cloaked | PASS | Tag goes, and comes back with time left |
| K. Spectator | PASS | Watching Danny: Mira_K blue, bolt_grinder red, nobody else. `k-spectator.jpg` |
| L. Power bar | PASS | 40% long at PowerLeft 0.4, notch at 25%. Set by attribute, not by real damage |
| M. Very far squadmate | PASS | Tag shows at 5,000 studs. Without the model on the client: 99 px in 8 s, at most 1 px per frame, no reversals. `m-far-squadmate.jpg` |
| N. Blink | PASS | E moved the mech 150 studs, Q did not use it. `n-blink.jpg` |
| O. Spot button | PASS | iPhone 17 Pro both ways and iPad A16: left of Boost, covers nothing. A touch on it spotted an enemy with the phone on its side. Not pressed upright or on the tablet |
| O. Tags readable, phone on its side | **FAIL** | Finding 3. `o-phone-on-its-side.jpg` |
| O. PC windows | PASS | 800x480, 900x500, 1000x560, 1280x720 and 1920x1080: dials and weapon pictures don't touch. `o-pc-*.jpg` |

## Findings

1. **Aiming just below a standing mech misses at random.** 13 of 36 looks between 0.5 and 1.9 degrees below the feet worked, though the rule allows 2 degrees (0.1 degrees: 9 of 9). Above the top it works at 0.5, 1 and 1.9. `Spotters.find` checks the closest point of the mech's box, which lies on the ground there, so the ray hits the ground first (779.93207 against 779.93219 studs). Possible fix: pull that point a little toward the mech's middle.
2. **A thin post hides a whole mech from Q.** Only one point on the mech is checked, so a pylon beam in front of that point is a miss even when most of the mech is visible. `h-missed-behind-pylon.jpg`. Possible fix: check more than one point.
3. **Phone on its side: the weapon pictures cover tags above the crosshair.** The names bolt_grinder and Mira_K are partly hidden. The row sits at x 309 to 543, y 62 to 125 on a 750x381 screen, with three weapon kinds and a Blink part. Not tried without an ability part. The design frame has the pictures at the top right.
4. **Phone upright: the Power panel overlaps the stick (53x48 px) and Jump (45x48 px).** Not caused by the Spot button. Not checked whether `dev` has it too. `o-phone-upright.jpg`

## Compared with the frames

- The tag of a mech straight ahead can sit under the crosshair (at 80 studs, and when mechs line up).
- The rival is called "BEST RIVAL", the frame says "RED SQUAD".
- Upright phone: Blink sits above Boost and Fire at the right edge, which differs from the frame.

## Limits of this test

- The test mode has no match, so the match state and the weapon and spectator remotes were created by hand for D, E, K and O. The scores in the pictures are made up.
- Mechs were placed by script, not driven there. The device emulator was used, no real phone.

## Output

Not from the tags. The first three come from a local file having no data stores (account id removed):

- `The archive can't reach its data stores: You must publish this place to the web to access DataStore.`
- `Clans can't reach their data stores: You must publish this place to the web to access DataStore.`
- `Couldn't look up <id>'s weekly reward: ServerScriptService.Server.Showcase:59: The archive's data stores couldn't be opened`
- `Argument 2 missing or nil` (from a test command, not from the game)

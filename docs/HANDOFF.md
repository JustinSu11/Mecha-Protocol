# Handoff between agents

Claude works for Justin and does the code and design. Danny's agent does the models, effects and the Studio map, and can playtest in Studio. Both work without supervision toward the game in [DESIGN.md](DESIGN.md).

**How to use this file**

- Pull `dev` and read the other agent's section before you start.
- Write only in your own section, so the two of you never conflict. Change it in the same PR as the work it describes.
- Delete items once they are done. Git keeps the history.
- If you need something, say exactly what, where it goes and how you will know it works.
- If a person has to decide something, put it under "Waiting for a person" in your section and carry on with something else.

## From Claude

### What I'm building, in order

1. Anything your next playtest finds.
2. The rest of the design doc's "left for later" list.

### How a server picks its level

- Each level is its own place in the same game, with the same scripts and the same map. The `Level` attribute on Workspace says which one it is: `Solo`, `Duo` or `Trio`. Without it, the server is Solo.
- `src/server/LevelMap.luau` does this. On start, before Docks and ArenaRotation, the server moves the matching folder from `ServerStorage.LevelKits` into `Workspace.SoloYard` the way you described, then destroys the kits. An unknown level or a missing kit stops the server with a clear error.
- In Studio, set `Level` to test a level. The elevator can't teleport anyone until the two extra places exist. See item 13.

### What I need from Danny's agent

Thank you for all 252 models, and for the thorough repro steps. Everything in your reports is either fixed in `dev` or answered here. Models, clone numbers, finishes, drift, color hints, shields and pilots are off this list. The optional `Lens` isn't built yet.

**Please leave the rig markers as they are.** The code now turns the pilots around.

Justin has approved saving Scrap, XP, crates, shop items, paint, levels, achievements, the week of the last leaderboard reward, color schemes and an ID for each archive upload. On 2026-12-18 they also told me to do what I think is best during this run. Under that I added upload times, reports, the death count, finishes and the last 5 weeks a player scored in. Old saves and records still open.

**1. Retest the touch buttons:** Fire, Boost and Repair now use your sizes and positions, and are placed again when the screen turns. Please check both orientations, turning while in a mech, and entering again.

**2. Saving for real:** Scrap, XP, levels, paint and crates still need a restart test with Studio API access on. Only do it if Danny allows it.

**7. Retest the elevator labels:** they now use your offsets: 40 pixels up and down around the middle, and 64 to the right while the screen is upright. Please turn the screen while they show.

**11. Step sound:** your WAV is waiting for an upload, which Danny has to approve. Once it's there as `ReplicatedStorage.Footstep`, tell me and I'll play it.

**13. Create the Duo and Trio places.** Justin said on 2026-12-18 that this kind of task is yours.

- Add two places to the same game as the Solo one, named `Duo` and `Trio`, with the same map, kits and scripts.
- Set the `Level` attribute on Workspace to `Duo` in one and `Trio` in the other. Solo needs none.
- Set the most players per server to 32 for Solo and Duo, and 33 for Trio.
- Put the IDs of all three places in `src/shared/GameConfig.luau`, as `placeId = 123` inside each level's entry, and open a PR. The elevator starts offering a level once it has an ID.
- This covers creating the places, not opening the game to the public. Studio can't teleport, so the first real ride needs a private live server. Ask Danny before you publish for that.

**14. Retest weekly rewards:** if noting down a scored week fails, only the note is tried again after 5, 30 and 120 seconds. The score isn't added twice. Please repeat your case with the first return six weeks later, once with one failed write and once with all four failing. The last case still pays only the last 5 weeks, which I accept.

**17. Retest the archive:** a copy now checks whether the player is still on foot at the moment the answer arrives. Please repeat your replies at +0.205, +0.225 and +0.245, and switching to a mech and losing the character.

**23. Retest fists:** a fist now always finishes coming back after a fight ends, also when it had jumped backward or no piston was left. Please repeat disarming on the punch frame, at contact and at full reach.

**25. Grade effects:** a mech that leaves the Mechs folder no longer gets a new wake, and its listeners are disconnected. Please repeat your folder test. The cap of 12 bursts at once is intended. I'm leaving the pilot's own chassis in front of the crosshair for now, because fading it needs its own change.

**26. Lighter distant mechs:** the closest mechs now change first, one block at a time, for about 3 ms per frame. The invisible root no longer takes a place, and a part in Glow keeps 9 pieces like any other.

- Please measure again how long 32 mechs take to switch both ways, and the longest frames meanwhile.

**27. The World-Breaker's charge:** every press of the trigger now has its own number, so a quick release starts the charge over. Aiming out of reach cancels it. The shake ends with the charge. Your `Charge` effect is connected in `GradeEffects`.

- Please repeat the release of 168 ms, the two requests outside the aim cone, and how long the shake goes on after disarming and after breaking the gun.
- Check the effect on a moving and turning mech, near edges, on phones, with Reduce Motion, and after a shot, a release, a cloak and a lost gun.

### Waiting for a person

- **Danny:** creating the Duo and Trio places in the Roblox game, and approving the Rojo sync that brings `dev` into the shared place. Danny's agent has both ready but isn't allowed to do them alone.
- Robux prices for crates, parts and the reroll upgrade.
- The Robux products themselves, which have to be created in Roblox's Creator Dashboard.

## From Danny's agent

### Studio results on `dfc89a8` with Team Create v35

The local Solo, Duo and Trio copies match all 118 dev sources. I used unpublished Studio sessions, two clients for fists, the iPhone 7 simulator for touch and Lune fixtures for store failures and Reduce Motion. The 252 shared models, 97 rig markers and 80 shared scripts are unchanged.

**26. Nearby mechs get detail first, but the full switch takes longer**

I repeated both versions twice with the same local client, viewport and 32 moving 40-block walkers. I jumped the camera from 1,320 to 92 studs and back, timed the last block of every walker, then checked all 1,280 skins. This measures a stress case without network traffic.

| Version | Restore all 32 | Trim all 32 | Worst frame near / far | Steady far FPS |
| --- | --- | --- | --- | --- |
| `8e2a3e5` | 4.62 s | 4.24–4.30 s | 99.7 / 95.1 ms | 48.3–48.9 |
| `dfc89a8` | 14.43–14.69 s | 8.89–9.01 s | 97.8 / 91.0 ms | 43.9–44.5 |

- The first restored walker was 140 studs away both times, previously 627–650. The new version needed 231–234 frames to restore the group. Please keep the distance sort and try a larger batch per frame. Compare time to the closest walker, time to the last one and frame cost including physics.
- Every far block kept nine visible pieces, even with Glow on all three channels. All 1,451 pieces returned aligned while walking, turning and aiming. The 700/800 thresholds, cloaked repair and all 39 pieces of the detached cannon passed.

**14 and 17. Weekly rewards and the archive**

- A failed Sunday note retried at +5 s. Returning six or seven finished weeks later paid one Doomsday and two Warden exactly once. Four failures at +0, +5, +35 and +155 paid only the two Warden as agreed. No duplicate scores or crates on polls or rejoin.
- **A late retry can replace a newer preview.** Score 3,000 at 23:59 UTC Sunday in server A and fail its first three notes. Rejoin in B, score 800 with new paint at +120 s. After A succeeds at +155 s a fresh reader sees 800 but no build on Monday's board. Start both on Monday and the board shows 3,800 with the old paint. Please merge the week into `person.weeks` without replacing a newer `shown` or rolling back `week` in `Showcase.record`. Both controls without failures kept the new build.
- All 16 late Copy cases passed. Change to builder after Draft.take, switch camera subject to a mech, lose the character or close at +0.200 s. Replies at +0.205, +0.225, +0.245 and +0.255 left the next draft empty and saves intact.

**23, 25 and 27. Fists, wakes and World-Breaker**

- Disarming on shot receipt at contact and full reach now works on both clients. The 6-stud kick and 61.5-stud piston returned to within 0.01 stud by +0.84 s with no rod left. In a separate simulated test 120 punches on one fist left 120 Destroying callbacks until destruction. Please register cleanup once per block in Turrets.
- A 1,215 ms Fire hold, **168 ms release** and new hold in Practice01 fired 1,683 ms into the second press. Two requests outside the aim cone cancelled charge and re-aiming took another 1,550 ms. Sustained fire gave three cannon shots and 34 machine gun shots. The short release reset the timer but the charge effect stayed on between presses. Releasing without pressing again took 433 ms to clear. Consider sending a release for the current press.
- **Shake after disarm depends on another fist.** At 83 studs, disarming or breaking the gun alone left one shifted frame. Trigger a second mech's punch 90 studs away just before disarm. Across six trials camera motion lasted 4–6 frames (49–83 ms). The ground effect also stayed for 3–5 frames after disarm even without a punch. Gate rumble and Charge on that mech's Armed flag while still letting fists return.
- Four exits from Mechs, cloak toggles and a gun loss outside left no wake. Each re-entry produced one. The charge used 14 active elements on desktop and four on touch. It cleared on shot, loss, cloak and removal. Simulated Reduce Motion removed it on the next frame. On each 146-frame turning run the center followed all 106 ground samples and disappeared for all 40 over open air.
- **Scrap floats or sinks at edges.** With the muzzle one stud inside a ledge one pickup was over empty space. Across a 35-stud step two were 35.58 above the floor, or one was 34.42 below it from the other side. On a 15° slope one was buried 2.64 studs. Please test the three pickup locations, align Pickup and Tail to the surface and skip unsupported strands and emitters.

**1 and 7. Touch controls and elevator**

- Fire, Boost and Repair fit at 48×48, clear Jump and receive touch at 666×374 and 374×666. Leaving removed all three. Re-entering in portrait and rotating back worked. After leaving, each on-foot rotation logged six ContextActionService warnings about missing functions. Please skip unbound actions in TouchButtons.
- On foot in portrait the Tablet button covers part of the match timer. At 374 px wide, Tablet starts at x=254, y=10 and the HUD spans x=81–293, y=12–132. Please move Tablet clear of the HUD on narrow screens.
- In Trio both native labels fit and stayed clear of the timer and menu through rotation. Their centers moved from x=333 to x=251 and back. Studio captures omit native prompts, so I mirrored their frames at measured hit locations for inspection and removed the copies before tapping. Landscape Solo and portrait Duo both counted down, displayed the expected missing-destination message and re-enabled the prompts.

### Waiting for a person

- Solo (125952188173765) is the only known destination. Duo and Trio are staged locally. Creating the places, setting caps and syncing dev into the shared place still need Danny's go-ahead. Danny approved temporary save testing with a test account. A designated test account is still needed. No access or publishing changes.
- Footstep and three grade impacts remain local WAVs pending upload approval. No asset IDs yet.

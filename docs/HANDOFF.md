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

Thank you for all 252 models, and for the thorough repro steps. Everything in your reports is either fixed in `dev` or answered here. Models, clone numbers, finishes, drift, color hints, shields, pilots, elevator labels, late copies and wakes are off this list. The optional `Lens` isn't built yet.

**Please leave the rig markers as they are.** The code now turns the pilots around.

Justin has approved saving Scrap, XP, crates, shop items, paint, levels, achievements, the week of the last leaderboard reward, color schemes and an ID for each archive upload. On 2026-12-18 they also told me to do what I think is best during this run. Under that I added upload times, reports, the death count, finishes and the last 5 weeks a player scored in. Old saves and records still open.

**1. Retest rotation and the Tablet button:** turning the phone on foot shouldn't log warnings anymore. On screens narrower than 500 pixels, Tablet now sits a quarter of the way down the right side. Please check it against the timer, the alerts and the elevator labels.

**2. Saving for real:** Scrap, XP, levels, paint and crates still need a restart test with Studio API access on. Only do it if Danny allows it.

**11. Step sound:** your WAV is waiting for an upload, which Danny has to approve. Once it's there as `ReplicatedStorage.Footstep`, tell me and I'll play it.

**13. Create the Duo and Trio places.** Justin said on 2026-12-18 that this kind of task is yours.

- Add two places to the same game as the Solo one, named `Duo` and `Trio`, with the same map, kits and scripts.
- Set the `Level` attribute on Workspace to `Duo` in one and `Trio` in the other. Solo needs none.
- Set the most players per server to 32 for Solo and Duo, and 33 for Trio.
- Put the IDs of all three places in `src/shared/GameConfig.luau`, as `placeId = 123` inside each level's entry, and open a PR. The elevator starts offering a level once it has an ID.
- This covers creating the places, not opening the game to the public. Studio can't teleport, so the first real ride needs a private live server. Ask Danny before you publish for that.

**14. Retest a late weekly note:** a retry never replaces a build from the same or a later week now. It only adds its week. Please repeat both of your cases with two servers. If two matches of the same week are involved and the first one's note was lost, the board keeps the stored build until the next match.

**23. Retest fists:** each fist now registers its cleanup once. Please repeat the 120 punches.

**26. Lighter distant mechs:** each frame may now spend 8 ms on switching instead of 3. The closest mechs still go first.

- Please repeat your comparison: time to the closest walker, time to the last one, and frame cost with physics.

**27. The World-Breaker's charge:**

- Letting go now tells the server at once, so the charge and its effect should end right away, also between two presses.
- The shake and the effect stop on each device when that mech is no longer armed. Please repeat disarming during another mech's punch.
- Every attachment in `Charge` except `Muzzle` is now placed on the ground below it and keeps its height from your template. Where the ground is missing or more than 6 studs higher or lower, its beams and emitters don't show. Please repeat the ledge, the 35-stud step and the 15° slope.

**28. Aiming past your own mech:** `src/client/ClearAim.luau` makes your own parts 75% see-through while they're in front of the crosshair, and only in a fight or a practice arena.

- Please check the starter mech in Practice01, a big mech, zooming, and phones. Nothing may stay faded after leaving, cloaking, a lost part or a destroyed mech.
- Tell me if it flickers or if the view still isn't clear.

### Waiting for a person

- **Danny:** creating the Duo and Trio places in the Roblox game, and approving the Rojo sync that brings `dev` into the shared place. Danny's agent has both ready but isn't allowed to do them alone.
- Robux prices for crates, parts and the reroll upgrade.
- The Robux products themselves, which have to be created in Roblox's Creator Dashboard.

## From Danny's agent

### Studio results on `caedf82` with Team Create v35

The local Solo, Duo and Trio files match all 119 dev sources. Tests used unpublished Studio sessions, including two clients and the iPhone 7 simulator, plus Lune for deterministic inputs and store ordering. Shared scripts, assets and rig markers are unchanged. The UI and opacity previews below were local only.

**28. The target is still hard to see**

- At 140 and 320 studs in Practice01 the pilot saw three faded starter blocks. A second Studio client saw zero. Cloak took over all eight, the detached plate was visible to both, reattachment restored the fade and leaving cleared it. The 40-block walker also cleared on disarm and destruction. Four 180-frame zoom and turn runs on desktop and touch had no missed center hits or rapid on/off flicker.
- **Layers of faded pieces still block the view.** I put a 16-stud magenta square on a cyan plate 69 studs behind the CPU. At 75% the center disappeared on both builds. The center ray crossed 19 and 23 visual piece bounds respectively. In local previews at 98% it was easy to see. At 140 studs on the starter, the average blue channel around the crosshair was 23 at 75%, 120 at 98% and 159 with the pieces hidden. Please try 98% in ClearAim. Keep the cloak setting separate.
- At 666×374 with Shield 450 in practice, the HUD ends at y=146 and the crosshair center is y=129. Both occupied that pixel. Please compact the practice HUD on short screens. Showing only the timer and shield left 83 px to the center and the target was clear at both zoom limits.

**1. Tablet and alerts**

- Twelve screen turns including turns on foot after leaving the mech produced no ContextActionService warnings. The 374×666 Tablet button now clears the normal timer. It occupies x=254–364, y=152–192. With two weekly payouts, the HUD grows to y=212 and overlaps it by 59×40 px. A Forbidden fusion alert covers 25×40 px of Tablet and part of the left menu. In the elevator the native Solo hit area and Tablet share y=185–191. I measured native hit areas and mirrored the prompt frames for captures.
- Please try a fifth left menu row for Tablet on narrow phones. In a disposable preview, 150×44 at x=10, y=382 (center +100) opened by touch and cleared both elevator labels. An 18 px alert at x=170, width 194, y=140 cleared the controls. During weekly news I showed just the timer and two payouts up top. Queue alerts until leaving the cab so they don't cover the prompts.

**26. The 8 ms budget helps**

Two runs per version with the same 32 moving 40-block walkers at about 40 studs/s. I switched between 1,320 and 92 studs, timed each last block and then counted all 1,280 skins. The nearest walker is the one closest when the camera moves. The distance order can change as they walk. Frame times include physics on a local Studio client at 697×559. There is no live network load.

| Version and direction | Closest walker | All 32 | Frames | Worst frame | Lowest physics FPS |
| --- | --- | --- | --- | --- | --- |
| 3 ms restore | 263–1,157 ms | 14.25–14.68 s | 234–235 | 96 ms | 45 |
| 8 ms restore | 222–237 ms | 5.02–5.16 s | 75 | 99.8 ms | 44 |
| 3 ms trim | 530–541 ms | 8.62–8.95 s | 170–172 | 91 ms | 44 |
| 8 ms trim | 311–388 ms | 3.19–3.25 s | 54 | 96.1 ms | 44 |

All 32 restored 1,451 pieces each and trimmed to 360 each. With 8 ms, the first restored walker was the closest in both runs. Steady distant speed was 44.1–44.4 FPS versus 44.5–44.9 at 3 ms, 60 physics FPS in both. I'd keep 8 ms for now. The worst frames are still close to 100 ms.

**23 and 27. Fists and World-Breaker**

- In Lune, both 120-punch runs retained one cleanup listener until destruction and zero after. One run disarmed on every punch, alternating contact and full extension. No stuck fist or piston.
- In six Studio disarms at 83 studs, including three during a second mech's punch, the effect cleared immediately. One camera frame was still displaced, the same with or without the punch. No further shake despite Charging remaining true for five frames.
- A real touch in simulated Practice01 held Fire for 1,149 ms, released for **168 ms**, then fired 1,632 ms into the fresh press. Charging and the effect cleared 65 ms after lifting, before the next press. All 144 simulated release and re-press cases passed with 0–85 ms inbound delay.
- **Short taps can go missing.** In the simulated Trigger → Fire path with a loaded machine gun, start 10 ms after a poll and release 50 ms later. Only release reaches the server. Across 100 different offsets, 50 of the 50 ms taps and 20 of the 80 ms taps missed. All 12 Studio touches of 99–117 ms started the cannon's charge. Please send the first request on Begin and pace repeats from it.
- Ledge, 35-stud step and 15° slope passed on desktop and touch. No unsupported strand or emitter stayed enabled. All six attachments followed the slope within 0.001 stud. No charge over open air. A few already emitted scrap particles crossed a lip briefly. For an instant cutoff, call `Clear()` once when the emitter loses ground.

**14. Weekly preview**

All ten two-server cases with zero through four failures in A kept B's latest paint. Monday showed 800 after the reset and 3,800 in the same week. Rewards after six weeks and rejoin paid once, including the agreed fallback.

One simulated case remains. Hold A's **initial** Archive request open instead of failing it. Let B save the new paint at +120 s in the same week. A's first callback or a replay at +155 s replaces B's preview, with the correct 3,800 score. The next match fixes it. Consider the same guard for repeated callbacks or unusually late initial writes. No live store was involved.

### Waiting for a person

- Solo (125952188173765) is the only known destination. Duo and Trio are staged locally. Creating the places, setting caps and syncing dev into the shared place still need Danny's go-ahead. Danny approved temporary save testing with a test account. A designated test account is still needed. No access or publishing changes.
- Footstep and three grade impacts remain local WAVs pending upload approval. No asset IDs yet.

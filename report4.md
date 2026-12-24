# Blue and red mech tags: fourth Studio test

PR 1249, branch `fix/no-mech-outlines` at b935694, tested 2026-12-24 in a local copy, one player, test mechs placed by script. No game code was changed. Positions are in pixels from the top left of the emulated screen.

| What | Result | Numbers |
|---|---|---|
| Galaxy A06 and A16 on their side with Blink: 2, 3 and 5 kinds | PASS | the row covers no crosshair, arcs, match lines, scores, button or stick, table below |
| Tap on a picture at the left, A06 | PASS | all three pick their weapon, the mech and the camera don't move, also when held for 1 s |
| **Finger slides on a picture at the left, A06** | **FAIL** | the stick starts and the mech walks, see below |
| Stick below the row | PASS | steers as usual, up and to the right |
| Tap a picture while another finger holds the stick | PASS | picks the weapon, and the mech keeps walking |
| Outside a match, A06 and A16, 3 kinds | PASS | row at 62, 143, 204x63: clear of Leave, the menu button and the text at the top |
| Tags, mech at the crosshair | PASS | 0 of 322 frames behind the pictures or scores, no jumps |
| Tags, mech below the row at the left | PASS | 0 of 186 frames behind, no jumps |
| iPhone 17 Pro on its side | PASS | row at the top right as before: 536, 62, 204x63 |
| PC 1280x720 | PASS | row at the bottom as before: 484, 619, 312x87 |
| Output | PASS | nothing from WeaponBar, WeaponPick, MechTags, TagPlace or Pilot |

## Still open: sliding on a picture

The pictures at the left lie inside the area of Roblox's moving stick. A clean tap is fine. When the finger moves while it is on a picture, the stick appears under it:

- **6 px wobble during a short tap:** the weapon is picked, but the mech also takes a small step (1.5 studs).
- **30 px slide up, about 1 s:** no weapon is picked, and the mech walks 71 studs.
- **30 px slide to the right:** the weapon is picked, and the mech walks 71 studs.

On the iPhone 17 Pro, where the row is at the top right, a 30 px slide down moves nothing.

The pictures should keep the whole touch, from the first contact until the finger lifts. I did not look for the cause in the code.

## The row on the small phones, with Blink

| Kinds | Galaxy A06 (706x339): x, y, w, h | Galaxy A16 (686x339): x, y, w, h | Where |
|---|---|---|---|
| 2 | 420, 108, 92, 59 | 410, 108, 88, 57 | right of the crosshair |
| 3 | 24, 140, 204, 63 | 24, 140, 204, 63 | left, below the match lines |
| 5 | 24, 140, 260, 63 | 24, 140, 250, 63 | left, below the match lines |

On the A06 the crosshair is at 353, 169.5, and its arcs and percent reach from about x 303 to 419.

## Notes

- In a match, the last match line ("Blink ready") sits right above the first pictures, with a few pixels between them.
- Outside a match the row starts right where the Leave button ends (y 143). They don't overlap, but they touch.

## Limits

The match state was created by hand. The phones were emulated, and the touches were sent by script. "Outside a match" means the mech without its match mark in the test mode, not a real visit to the practice arena.

## Fifth check: the sliding finger, at ab9c77b

Same setup: a local copy, emulated phones, touches sent by script. **The fix at ab9c77b doesn't stop the stick yet.** A small addition does, tried only in the local copy.

### Touches on a picture, Galaxy A06 on its side, 3 kinds with Blink

Every touch picked its weapon, with one weapon change.

| Touch | ab9c77b: studs moved | ab9c77b: stick | With the addition: studs moved | With the addition: stick |
|---|---|---|---|---|
| Short tap, 6 px wobble | 6.2 | appears | 0 | none |
| 30 px up, about 1 s | 75.8 | appears | 0 | none |
| 30 px right, about 1 s | 58.9, camera turned 2.5 degrees | appears | 0, camera still | none |
| 150 px down | 82.3 | appears | 0 | none |

### Why

- `KeepFinger` does what it says: an action bound below it got no Change or End of that finger.
- Roblox's stick doesn't ask ContextActionService any more. It listens through the Input Action System: `PlayerModule.InputContexts.TransformerContext.ThumbstickAction` (context priority 300, a `TouchPosition` binding).
- The picture swallows the press, but the stick starts at the finger's next move.

Tried without success: `InputSink.All` on the pictures, and an own `InputContext` with `Sink` on, at priorities 301 and 5000. It got the finger too, but didn't hold it back from the stick.

### What worked, in `src/client/WeaponBar.luau`

After `local fingers`:

```lua
	-- Roblox's stick while a finger on a picture keeps it off.
	local stopped: InputAction? = nil

	-- The stick takes its touches from an InputAction, which no sink holds back. One that is already in use goes on.
	local function stopStick()
		local action = game:GetService("StarterPlayer"):FindFirstChild("ThumbstickAction", true)
		if action and action:IsA("InputAction") and action.Enabled then
			local at: unknown = action:GetState()
			if typeof(at) ~= "Vector2" or at.X < 0 then
				action.Enabled = false
				stopped = action
			end
		end
	end
```

In the button's `InputBegan`, right after `fingers[input] = true`:

```lua
				stopStick()
```

In `UserInputService.InputEnded`, right after `fingers[input] = nil`:

```lua
		if stopped and next(fingers) == nil then
			stopped.Enabled = true
			stopped = nil
		end
```

- The lines ran in Studio, but not through `lune run check`.
- The four touches also passed without `KeepFinger`, so it may not be needed. That was tried with an equivalent test script, not with these exact lines.
- The action was found under `StarterPlayer` in the running client. If Roblox renames or moves it, the lines do nothing and the old problem comes back.
- If a touch ever ended without `InputEnded`, the stick would stay off. That didn't happen here, but a call or switching apps during a touch wasn't tested.

### The rest

| What | Tested with | Result |
|---|---|---|
| Stick below and beside the row | the addition | PASS, 92 and 81 studs |
| Second finger slides on a picture while the stick is held | the addition | PASS, picks once, the mech keeps walking |
| Second finger taps a picture while the stick is held | equivalent test script | PASS, picks once, the mech keeps walking |
| Stick at the next touch after a slide | the addition | PASS |
| Row goes away while a picture is held (mech not Armed) | the addition | PASS, the next stick touch and tap work |
| Picture held first, then a second finger on the stick | equivalent test script | **limit:** the stick doesn't start until the first finger lifts, and the camera turned 19 degrees |
| iPhone 17 Pro: tap, wobble, 30 px down, 60 px left | ab9c77b | PASS, one weapon change each, 0 studs, camera still |
| PC 1280x720, mouse click on two pictures | ab9c77b | PASS, one weapon change each |
| Outside a match, A06 | ab9c77b | PASS, 8 px between Leave (ends at y 143) and the row (starts at y 151) |
| Output | both | PASS, nothing from WeaponBar |

## Sixth check: `KeptTouch`, at 8429d0a

Same setup: a local copy, emulated phones, touches sent by script. **All points pass.**

### Galaxy A06 on its side, 3 kinds with Blink

| Touch on a picture | Weapon changes | Studs moved | Camera | Stick at the next touch |
|---|---|---|---|---|
| Short tap, 6 px wobble | 1 | 0 | still | works, 77 studs |
| 30 px up, about 1 s | 1 | 0 | still | works, 66 studs |
| 30 px right, about 1 s | 1 | 0 | still | works, 64 studs |
| 150 px down | 1 | 0 | still | works, 68 studs |
| Held still for 4 s | 1 | 0 | still | works, 63 studs |

- No stick appeared in the slides. In the wobble test its resting circle was still on screen, as it was before the first touch, but the mech didn't move.
- While the stick is held, a second finger that slides on a picture picks once, and the mech keeps walking.
- With a finger held on a picture, the stick's action is on again after 2.04 s.
- **What follows from the 2 seconds:** a finger that rests on a picture for 3 s and then slides 30 px up does start the stick (47 and 50 studs in two tries).

### iPhone 17 Pro and PC

| What | Result |
|---|---|
| iPhone 17 Pro on its side: tap, 6 px wobble, 30 px down, 60 px left | PASS, one weapon change each, 0 studs, camera still |
| PC 1280x720: click on each picture | PASS, one weapon change each |
| PC: keys 1, 2 and 3 | PASS, one weapon change each |
| Q on an enemy at about 600 studs | PASS, red tag for 15.0 s |
| Squadmates | PASS, both have a blue tag all the time |
| Outlines | PASS, no Highlight in the running game |
| E | PASS, Blink moved the mech 150 studs |
| Output | PASS, no errors from our scripts |

The output had one warning, "Infinite yield possible" for `MatchState` from `MatchRewardPopup`. The test mode has no match, and `MatchState` was created by hand after the start, so the warning comes from the test setup.

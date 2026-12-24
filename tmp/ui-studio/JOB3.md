# Studio try of the new screens

Draft PR 1327, branch `feat/ui-like-the-artifact`. Justin picked a design on pictures of our own screens and asked on 2026-12-24 for the game's UI to "look like the artifact you showed with colors and design". The pictures are in `docs/screens/colors/` (what Justin picked) and `docs/screens/game/` (what the game should draw now) on that branch. They were drawn without Roblox, so this test says whether Roblox draws the same.

## Rules

- **A local copy only.** Never open, save or publish the shared place. Upload nothing: the six new icons are missing on purpose, and words or a model stand in their place.
- Build the branch with rojo in a new temporary folder of your own, swap its scripts into a copy of the newest local map file (as in the last two tries), and open it with `open_place`.
- Before opening Studio: drive C needs at least 20 GB free, the PC at least 10 GB of free memory, and at most one other Studio window may be open (it takes 5 to 10 GB of memory each). Otherwise don't open it and tell me. Look at the free memory again right after opening and once in between: under 6 GB, save the report, close your window and tell me. One window of your own. Close it at the end, never another one.
- Don't touch the checked out branch in `D:\projects\Mecha-Protocol` and don't edit the game's code. If something is refused, write it down and go on with the rest.
- The window has to be closed by 14:50 UTC (6:50 AM in San Diego). No frame rate tests. If time runs out, step 1 to 4 matter most, then 9. Push the report after step 3 and again at the end.

## The checker

`check.luau` beside this file runs on the client during play. It prints cut text, things off the screen, words under Roblox's own buttons, and card grids that leave room for another card. Run it on every screen you take a picture of and keep its lines in the report. A line can be harmless, so look at the picture before you call it a mistake.

## Second try, after the stop at 13:09 UTC

Fetch this branch again and build the game from it anew. Start with step 6, because it needs a fresh join, then A, then go on with step 2 where you stopped (PC hangar and Awards are done), then 3, 4, B, 9, 7, 5. Step 8 is done. New since then: the tabs in Daily start 20 pixels in, like the rows below them, and on an upright phone the shop's tabs start 8 pixels in, like its cards.

Two new steps, both matter as much as 1 to 4:

- **A. Build like a new player,** in the new screens: an upside down T of five cubes, a track under its middle with one click, two legs with the mirror. Once on a PC with the mouse, once in the iPhone emulator with two taps for each part. Every click has to say what happened: the part is there, or a red line says why not.
- **B. Spotting is never blocked by mistake.** The server now checks that a pilot's camera can be where their device says. Put your mech on flat ground, right in front of a wreck, with its back to a ridge or slope, beside a wall and under a crane or roof, with a practice mech in plain sight. Turn the camera all the way around in steps of 45 degrees at the closest and the farthest zoom, aim at the mech and press Q (or fire the `Spot` remote from the client with the real camera). Count presses and red tags. Where the crosshair is on the mech and it stays without a tag and without "Nobody spotted", write down both positions.

Step 10, one minute, on the server in edit mode: something in the place asks for `rbxassetid://nil`, as a picture and as a sound. No script in `src/` builds that address, so it is saved in the map. This names it:

```lua
local function look(item, name)
	local ok, value = pcall(function() return item[name] end)
	return ok and type(value) == "string" and string.find(value, "nil", 1, true) ~= nil
end
for _, item in game:GetDescendants() do
	for _, name in { "Texture", "TextureID", "Image", "SoundId", "ColorMap", "NormalMap", "RoughnessMap", "MetalnessMap", "MeshId" } do
		if look(item, name) then print(name, item:GetFullName()) end
	end
end
```

Only write down what it prints. Change nothing.

## Steps

1. **Errors.** Join, open every window once, play a short fight. List every error or warning that names a script of ours.
2. **PC, 1280x720.** Hangar on foot beside the rig (with CLIMB IN), Shop: Featured, Parts, Crates, a part's page, Black Market, Extras with the starter pack, Season. Builder closed and with the parts open. Fight, the card after being destroyed, results. Parts window, Daily, Clan, Stats, Titles, Awards, Travel. A picture and the checker for each.
   Put hangar, Featured, Parts, builder and fight next to the same picture in `docs/screens/game/` and list every difference a player would see: letter size, place, color, shadow, the light behind a model, the green ribbon at a card's corner.
3. **Bigger and odd sizes.** Shop Parts, Crates and Featured, the hangar and the builder with the parts open at 1366x768, at 1920x1080 and as a TV (1920x1080, display size Large). Everything should be 1.07, 1.5 and 1.73 times as big, and every full line of cards should reach the right edge.
4. **Phones and tablets.** iPhone 17 Pro on its side and upright, Galaxy A06 on its side, iPad on its side and upright: hangar, Shop Featured, Shop Parts, builder closed and with the parts open, fight. On the iPad in the builder: REMOVE, ROTATE, REDO, CENTER and ARCHIVE are there and work with a touch.
5. **Prompts.** CLIMB IN shows once, not also as Roblox's black one, and a click or tap on it works. Walk away: it goes. With a controller as the last input it names the controller's button.
6. **The first opening of a window.** Join, wait 10 seconds, open Daily first: its heading and tabs are clear of Roblox's buttons at once, not only after resizing.
7. **Flip.** Point at a crate card with "x3" on it: the tag stays white with dark letters. Select a choice on the card after being destroyed with `GuiService.SelectedObject` and a controller as input: the key on it can be read.
8. **First screens.** Print `workspace.CurrentCamera.ViewportSize` from the first line of a LocalScript in StarterPlayerScripts, in play. It tells whether Roblox really starts with a size of one pixel.

9. **Six finds of your last try, now fixed in this branch.** The red damage flash reaches the edges of an iPhone on its side. The Leaderboard hides the menu buttons on iPad and TV, and they come back when it closes. "MACHINE GUN LOST" and the kill list have a dark plate and can be read on orange sand. Junk names can be read on the shop's and the crate's page. With a controller, Paint starts on the picked color. On a Galaxy A06 the kill list stays clear of the jump button.

## Report

On your own branch `claude/project-thread-v3wdhi`: go on in `report3.md` (a table: step, result, numbers) and `pictures3/` as JPG, at most 1280 wide, upright ones at full height. No account ids or names of real people. Then answer with the branch, the worst five things, and whether your window is closed.

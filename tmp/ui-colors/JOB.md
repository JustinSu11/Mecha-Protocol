# Try the new screen colors in Studio

PR 1277, branch `feat/ui-colors-gray-green`. Justin picked "Dark gray, green shop" with a hover flip on 2026-12-24. The pictures of how it should look are in `docs/screens/colors/` on that branch. Nothing here goes into the shared place.

## Rules

- **A local copy only.** Never open, save or publish the shared place. Build the branch with rojo in a new temporary folder, swap its scripts into a copy of the newest local map file, and open it in a Studio window of its own with `open_place`. Other sessions have windows open: leave those alone, and close only yours at the end (`save_place`, then `close_place`).
- Don't touch the checked out branch in `D:\projects\Mecha-Protocol`, and don't edit code of the game. Use `git archive` or a worktree of your own.
- If something is refused, stop that step, write it down and go on with the rest.

## What to do

Play with one player (the tester kit gives every part and Scrap). Take each picture at the PC size 1280x720 unless it says otherwise, as JPG.

1. **Errors.** After joining and opening every window once, read the output. List every error or warning that names a script of ours, with its line. This is the most important result: a missing color shows up as `attempt to index nil` or `invalid argument`.
2. **Pictures of every screen.** Hangar on foot, each tab of the Shop, a part's page, a crate's page, Parts (inventory) with a part picked, Fuse, Daily (each tab), Awards, Travel, Invite, Clan, Stats, Titles, Change emotes, the Leaderboard tablet, the builder (parts, paint, the checks panel with a mech that has a problem and with one that is ready), the emote wheel, the wheel around the pilot if you can, a fight HUD, the results of a match (set the match state by hand if there is no match, as in the mech tags test).
3. **The flip.** With real pointer moves (`UserInputService:CreateVirtualInput`) go onto and off these: a button at the left edge, the Shop button, a shop tab, a card in the shop, a Buy button with enough Scrap, a Buy button without enough, a row in Travel, a card in the parts window, CLOSE. Take one picture while the pointer is on it and one after it left. Check for each:
   - the whole button turns white (on cards only the plate with the name), its words and icon are dark and can be read, and nothing is doubled or shifted
   - after leaving, every color and text is exactly as before. Compare `TextColor3`, `ImageColor3`, `BackgroundColor3`, `Text` of the button and everything in it before and after
   - going over ten buttons quickly leaves none of them white
   - a button that opens a window: when the window is closed again, the button isn't stuck white
   - a tab that gets picked while the pointer is on it shows as picked afterwards
4. **Controller.** Set `GuiService.SelectedObject` to a button at the left edge, to a shop card and to a Buy button, and back to nil. The same flip has to happen and go away.
5. **Text that changes while flipped.** Hold the pointer on a button whose text or price changes (for example a Buy button while the Scrap goes from enough to too little, set by script on the server). The new text has to show, and the right colors after leaving.
6. **Prices.** With 0 Scrap, prices in the shop are red with a lock in front and still fit in their card, also a card in Featured or Black Market with an old and a new price.
7. **Sizes.** Repeat pictures of the hangar, Shop Featured, Shop Parts, the builder and the fight HUD on: iPhone 17 Pro on its side, a Galaxy A06 on its side, iPhone upright, iPad, and as a TV (emulator with a ten foot or console device, 1920x1080, `ViewportDisplaySize` Large if it can be set). Say where text is cut off, covers something or can't be read.
8. **Speed.** With the parts window open, 32 cards or more, note the frame time with and without the pointer moving over the cards.

## Report

Push a branch `tmp/ui-colors-report` with `report.md` (a table: what, result, numbers) and the pictures as JPG, at most 1280 wide, about 100 KB each. Push early: first the errors and the pictures of steps 1 and 2 as soon as you have them, then the rest. No account ids or names of real people in it. Then answer with the name of the branch and the worst three things you found.

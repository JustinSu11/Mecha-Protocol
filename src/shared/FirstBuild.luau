--!strict
-- The three short tips for a player who has never saved a mech: pick a part, put it on, save. The builder shows one at
-- a time and marks what to press.
local BuildRules = require("./BuildRules")
local Inventory = require("./Inventory")
local MechLayout = require("./MechLayout")

local FirstBuild = {}

-- In the `extras` of a save, and so an attribute of the player: they saved a mech before, so the tips stay away.
FirstBuild.DONE = "HasBuilt"
FirstBuild.STEPS = 3

export type Input = "Keys" | "Touch" | "Gamepad"
-- What to press next: the button that opens the list, a part in it, or SAVE.
export type Mark = "Parts" | "Card" | "Save"
export type Tip = { step: number, text: string, mark: Mark? }
export type View = {
	input: Input,
	hasPart: boolean,
	-- Whether the mech has a part that the saved one doesn't have there.
	hasAdded: boolean,
	isListOpen: boolean,
	-- Whether the mouse or a stick steers the camera, so nothing on the screen can be pressed.
	isFlying: boolean,
	-- Whether a part waits for the second tap on a phone.
	isWaiting: boolean,
	-- What the connected controller calls its buttons for the list, for choosing in it and for placing a part.
	pad: { parts: string, choose: string, place: string },
}

local function pick(input: Input, keys: string, touch: string, gamepad: string): string
	return if input == "Keys" then keys elseif input == "Touch" then touch else gamepad
end

-- The tip only depends on what the player has done, so undoing a step brings its tip back.
function FirstBuild.tip(view: View): Tip
	local input, pad = view.input, view.pad
	if view.hasAdded then
		local text = if view.isFlying
			then pick(
				input,
				"Press Q, then click SAVE to keep it",
				"Tap SAVE to keep it",
				`Press {pad.parts}, then pick SAVE to keep it`
			)
			else pick(input, "Click SAVE to keep it", "Tap SAVE to keep it", "Pick SAVE to keep it")
		return { step = 3, text = text, mark = "Save" }
	elseif view.isListOpen then
		local text = if view.hasPart
			then pick(
				input,
				"Click it again to build with it",
				"Tap it again to build with it",
				`Press {pad.choose} again to build with it`
			)
			else pick(
				input,
				"Click a part to pick it",
				"Tap a part to pick it",
				`Press {pad.choose} on a part to pick it`
			)
		return { step = 1, text = text, mark = "Card" }
	elseif not view.hasPart then
		local text = pick(input, "Press Q to see your parts", "Tap PARTS", `Press {pad.parts} to see your parts`)
		return { step = 1, text = text, mark = "Parts" }
	end
	local tap = if view.isWaiting then "Tap the same spot again to add it" else "Tap your mech where it should go"
	return {
		step = 2,
		text = pick(input, "Point at your mech and click to add it", tap, `Point at your mech and press {pad.place}`),
	}
end

-- Whether the player put something on since the last save, also when they took something else off. `hasAdded` in a view.
function FirstBuild.hasAdded(saved: BuildRules.Build, build: BuildRules.Build): boolean
	local before: { [string]: string } = {}
	for _, placed in saved do
		if placed.cell then
			before[MechLayout.cellKey(placed.cell)] = placed.id
		end
	end
	for _, placed in build do
		if placed.cell and before[MechLayout.cellKey(placed.cell)] ~= placed.id then
			return true
		end
	end
	return false
end

-- The part to start with: one they own and haven't placed, such as from their first crate, or else a free block.
function FirstBuild.part(entries: { Inventory.Entry }): Inventory.Entry?
	local free: Inventory.Entry? = nil
	for _, entry in entries do
		if entry.left == math.huge then
			free = free or entry
		elseif entry.left > 0 then
			return entry
		end
	end
	return free
end

return FirstBuild

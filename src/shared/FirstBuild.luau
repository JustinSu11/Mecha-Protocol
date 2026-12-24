--!strict
-- The three short tips for a player who has never saved a mech: pick a part, put it on, save. The builder shows one at
-- a time and marks what to press.
local BuildEdit = require("./BuildEdit")
local BuildRules = require("./BuildRules")
local Inventory = require("./Inventory")
local MechLayout = require("./MechLayout")
local Parts = require("./Parts")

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
	-- Whether their first new weapon glows in its place, so one click or tap anywhere puts it on.
	isReady: boolean,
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
	if view.isReady then
		return {
			step = 2,
			text = pick(
				input,
				"Click to put it on the glowing spot",
				"Tap to put it on the glowing spot",
				`Press {pad.place} to put it on the glowing spot`
			),
		}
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

-- Where the first new weapon goes by itself: the free spot closest to the mirror image of a gun the mech has, so a
-- cannon on the right shoulder gets its partner on the left one. Nothing for any other kind of part, and nothing if the
-- mech couldn't fight with it anywhere.
function FirstBuild.spot(build: BuildRules.Build, id: string, owned: { [string]: number }): BuildEdit.Aim?
	if Parts.list[id].kind ~= "Weapon" then
		return nil
	end
	local spots = MechLayout.place(build)
	local across: MechLayout.Vec? = nil
	for index, placed in build do
		if Parts.list[placed.id].kind == "Weapon" then
			local at = spots[index].position
			across = { x = -at.x, y = at.y, z = at.z }
			break
		end
	end
	if not across then
		return nil
	end
	local best: BuildEdit.Aim?, least = nil, math.huge
	local each, taken = MechLayout.cells(build)
	for index, cells in each do
		for _, held in if MechLayout.holds(build[index].id) then cells else {} do
			for face in BuildRules.FACES do
				local out = MechLayout.faceOut(face)
				local cell = { x = held.x + out.x, y = held.y + out.y, z = held.z + out.z }
				if taken[MechLayout.cellKey(cell)] then
					continue
				end
				local at: BuildEdit.Aim = { cell = cell, face = face, point = across }
				local step = BuildEdit.plan(build, spots, id, at, 0, false, owned)[1]
				local x, y, z =
					step.spot.position.x - across.x, step.spot.position.y - across.y, step.spot.position.z - across.z
				local away = x * x + y * y + z * z
				-- A gun has to look forward from there.
				if away < least and not step.blocked and step.spot.back.z > 0.9 then
					local with = BuildEdit.add(build, id, step.at, step.turn)
					if #MechLayout.problems(with) == 0 and #BuildRules.problems(with, owned) == 0 then
						best, least = at, away
					end
				end
			end
		end
	end
	return best
end

return FirstBuild

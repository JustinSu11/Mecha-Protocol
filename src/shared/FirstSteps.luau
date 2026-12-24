--!strict
-- Six jobs that a new player does once, in any order, each with a reward. They never run out and never block anything.
-- After RIVALS' Beginner Tasks and Adopt Me!'s reward list for new players.
local BuildRules = require("./BuildRules")
local Levels = require("./Levels")
local StarterKit = require("./StarterKit")

local FirstSteps = {}

-- `how` says where to do it, and `yardHow` says it for a hangar with a yard in place of airlocks. Each gives Scrap or one crate, by
-- crate ID.
export type Step = { id: string, name: string, how: string, yardHow: string?, scrap: number?, crate: string? }
-- The parts of a save it needs.
export type Save = {
	builds: { BuildRules.Build },
	selected: number,
	scrap: number,
	xp: number,
	crates: { [string]: number },
	feats: { [string]: number },
	extras: { [string]: number },
}

-- The jobs are the plan Justin chose on 2026-12-24. The amounts are Claude's choice: together they are a bit more than
-- one good match pays. Saves store the IDs, so never change one.
FirstSteps.list = {
	{ id = "Target", name = "Beat the target", how = "Or destroy any mech in a match", scrap = 300 },
	{ id = "Part", name = "Put a part on", how = "Open the builder at your dock", scrap = 300 },
	{
		id = "Match",
		name = "Finish a match",
		how = "Walk into an airlock in the break",
		yardHow = "Drive into the yard in the break",
		scrap = 500,
	},
	{ id = "Kill", name = "Destroy a mech", how = "Shoot its parts off in a match", scrap = 500 },
	{ id = "Paint", name = "Paint your mech", how = "Paint it in the builder and save", scrap = 300 },
	{ id = "Level", name = "Reach level 3", how = "Every match gives XP", crate = "Rustbox" },
} :: { Step }
local LEVEL = 3

-- Where a done step is kept, in the `extras` of a save and so as an attribute of the player.
function FirstSteps.key(id: string): string
	return `Step{id}`
end

-- Whether the mech has more of any part than the starter mech.
local function hasNewPart(build: BuildRules.Build): boolean
	local more: { [string]: number } = {}
	for _, placed in StarterKit.build do
		more[placed.id] = (more[placed.id] or 0) - 1
	end
	for _, placed in build do
		more[placed.id] = (more[placed.id] or 0) + 1
		if more[placed.id] > 0 then
			return true
		end
	end
	return false
end

local function isPainted(build: BuildRules.Build): boolean
	for _, placed in build do
		if placed.paint or placed.finish then
			return true
		end
	end
	return false
end

-- Gives every step the player has done and not been paid for, and returns them. Safe to run any number of times.
-- `beatTarget` is whether they just beat the target of their first fight. Whoever skipped it destroys any mech instead.
function FirstSteps.claim(save: Save, beatTarget: boolean?): { Step }
	local build = save.builds[save.selected]
	local hasKill = (save.feats.Kills or 0) > 0
	local isDone: { [string]: boolean } = {
		Target = beatTarget == true or hasKill,
		Part = hasNewPart(build),
		-- Only matches give XP.
		Match = save.xp > 0,
		Kill = hasKill,
		Paint = isPainted(build),
		Level = Levels.at(save.xp) >= LEVEL,
	}
	local new: { Step } = {}
	for _, step in FirstSteps.list do
		local key = FirstSteps.key(step.id)
		if isDone[step.id] and not save.extras[key] then
			save.extras[key] = 1
			save.scrap += step.scrap or 0
			if step.crate then
				save.crates[step.crate] = (save.crates[step.crate] or 0) + 1
			end
			table.insert(new, step)
		end
	end
	return new
end

function FirstSteps.get(id: string): Step?
	for _, step in FirstSteps.list do
		if step.id == id then
			return step
		end
	end
	return nil
end

-- How many steps are done, and the one to do next. Nothing is next once all are done. The target only stands there in
-- the first fight, so for whoever skipped it that step is never the next one while there is another.
function FirstSteps.progress(isDone: (id: string) -> boolean): (number, Step?)
	local done = 0
	local next: Step? = nil
	for _, step in FirstSteps.list do
		if isDone(step.id) then
			done += 1
		elseif not next or next.id == "Target" then
			next = step
		end
	end
	return done, next
end

return FirstSteps

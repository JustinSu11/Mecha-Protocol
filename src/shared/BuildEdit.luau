--!strict
-- Changes to a build while a player edits it. Each one returns a new build and leaves the old one alone.
local BuildRules = require("./BuildRules")
local Parts = require("./Parts")

local BuildEdit = {}

export type Snap = { parent: number, snap: number }

-- Every spot where another part can still go.
function BuildEdit.freeSnaps(build: BuildRules.Build): { Snap }
	local taken: { [string]: boolean } = {}
	for _, placed in build do
		taken[`{placed.parent}:{placed.snap}`] = true
	end
	local free: { Snap } = {}
	for parent, placed in build do
		for snap in Parts.list[placed.id].snaps do
			if not taken[`{parent}:{snap}`] then
				table.insert(free, { parent = parent, snap = snap })
			end
		end
	end
	return free
end

function BuildEdit.add(build: BuildRules.Build, id: string, at: Snap): BuildRules.Build
	local changed = table.clone(build)
	table.insert(changed, { id = id, parent = at.parent, snap = at.snap })
	return changed
end

-- Removes a part and everything it was holding. The CPU stays, because every build starts from it.
function BuildEdit.remove(build: BuildRules.Build, index: number): BuildRules.Build
	if index == 1 then
		return build
	end
	local changed: BuildRules.Build = {}
	-- Where each kept part ended up. Parents come first, so theirs is always known already.
	local movedTo: { [number]: number } = {}
	for old, placed in build do
		local parent = if placed.parent then movedTo[placed.parent] else nil
		if old == 1 or (old ~= index and parent) then
			local kept = table.clone(placed)
			kept.parent = parent
			table.insert(changed, kept)
			movedTo[old] = #changed
		end
	end
	return changed
end

-- Colors one channel of one part.
function BuildEdit.paint(build: BuildRules.Build, index: number, channel: number, color: number): BuildRules.Build
	local changed = table.clone(build)
	local part = table.clone(build[index])
	local coat = if part.paint then table.clone(part.paint) else { 0, 0, 0 }
	coat[channel] = color
	part.paint = coat
	changed[index] = part
	return changed
end

function BuildEdit.paintAll(build: BuildRules.Build, channel: number, color: number): BuildRules.Build
	local changed = build
	for index in build do
		changed = BuildEdit.paint(changed, index, channel, color)
	end
	return changed
end

-- Gives one part all three colors at once.
function BuildEdit.coat(build: BuildRules.Build, index: number, coat: { number }): BuildRules.Build
	local changed = table.clone(build)
	local part = table.clone(build[index])
	part.paint = table.clone(coat)
	changed[index] = part
	return changed
end

function BuildEdit.coatAll(build: BuildRules.Build, coat: { number }): BuildRules.Build
	local changed = build
	for index in build do
		changed = BuildEdit.coat(changed, index, coat)
	end
	return changed
end

-- Gives one part a finish. 0 takes it off.
function BuildEdit.finish(build: BuildRules.Build, index: number, finish: number): BuildRules.Build
	local changed = table.clone(build)
	local part = table.clone(build[index])
	part.finish = finish
	changed[index] = part
	return changed
end

function BuildEdit.finishAll(build: BuildRules.Build, finish: number): BuildRules.Build
	local changed = build
	for index in build do
		changed = BuildEdit.finish(changed, index, finish)
	end
	return changed
end

return BuildEdit

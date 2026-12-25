--!strict
-- A build waiting for the builder to open: one copied from the archive, or changes that a match cut short. The server checks
-- it again on save.
-- It waits with the mech that was in the dock, so saving it never replaces another saved mech.
local BuildRules = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("BuildRules"))

local Draft = {}

-- `note` is what the builder says about it. Without one it is a copy from the archive.
type Waiting = { build: BuildRules.Build, note: string? }

local waiting: Waiting? = nil
-- The saved mech in the dock, once the Mechs page has said which, and what waits for the others.
local dock: number? = nil
local parked: { [number]: Waiting } = {}

function Draft.set(build: BuildRules.Build, note: string?)
	waiting = { build = build, note = note }
end

-- Returns the waiting build once, with its note, then forgets it.
function Draft.take(): (BuildRules.Build?, string?)
	local taken = waiting
	waiting = nil
	if taken then
		return taken.build, taken.note
	end
	return nil, nil
end

-- Call with the saved mech that is in the dock now.
function Draft.follow(index: number)
	local before = dock
	if before and before ~= index then
		if waiting then
			parked[before] = waiting
		end
		waiting = parked[index]
		parked[index] = nil
	end
	dock = index
end

-- Whether a build waits for this saved mech.
function Draft.has(index: number): boolean
	if index == dock then
		return waiting ~= nil
	end
	return parked[index] ~= nil
end

return Draft

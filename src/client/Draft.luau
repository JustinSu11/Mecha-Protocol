--!strict
-- A build copied from the archive, waiting for the builder to open. The server checks it again on save.
-- It waits with the mech that was in the dock, so saving it never replaces another saved mech.
local BuildRules = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("BuildRules"))

local Draft = {}

local waiting: BuildRules.Build? = nil
-- The saved mech in the dock, once the Mechs page has said which, and what waits for the others.
local dock: number? = nil
local parked: { [number]: BuildRules.Build } = {}

function Draft.set(build: BuildRules.Build)
	waiting = build
end

-- Returns the copied build once, then forgets it.
function Draft.take(): BuildRules.Build?
	local build = waiting
	waiting = nil
	return build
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

-- Whether a copy waits for this saved mech.
function Draft.has(index: number): boolean
	if index == dock then
		return waiting ~= nil
	end
	return parked[index] ~= nil
end

return Draft

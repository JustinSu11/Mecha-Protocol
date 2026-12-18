--!strict
-- A build copied from the archive, waiting for the builder to open. The server checks it again on save.
local BuildRules = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("BuildRules"))

local Draft = {}

local waiting: BuildRules.Build? = nil

function Draft.set(build: BuildRules.Build)
	waiting = build
end

-- Returns the copied build once, then forgets it.
function Draft.take(): BuildRules.Build?
	local build = waiting
	waiting = nil
	return build
end

return Draft

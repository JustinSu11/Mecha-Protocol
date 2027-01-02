--!strict
-- Which mode this server's own matches have.
local GameConfig = require(game:GetService("ReplicatedStorage").Shared.GameConfig)

local LevelMap = {}

-- The Level attribute on Workspace, such as Teams, or Solo without one.
function LevelMap.level(): string
	local level = workspace:GetAttribute("Level")
	if level == nil then
		return "Solo"
	end
	assert(typeof(level) == "string" and GameConfig.Levels[level], `There is no level {level}`)
	return level
end

return LevelMap

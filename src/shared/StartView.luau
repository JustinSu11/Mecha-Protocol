--!strict
-- Where the camera may start when a player arrives at their rig in the hangar: behind them if that is clear, then
-- the nearest sides, and in front of them last.
local StartView = {}

-- How many directions around the player are tried.
StartView.DIRECTIONS = 8

-- The order to try them in, as steps around the player away from straight behind, which is 0.
function StartView.order(): { number }
	local steps = { 0 }
	for away = 1, StartView.DIRECTIONS // 2 do
		table.insert(steps, away)
		if away ~= StartView.DIRECTIONS - away then
			table.insert(steps, StartView.DIRECTIONS - away)
		end
	end
	return steps
end

return StartView

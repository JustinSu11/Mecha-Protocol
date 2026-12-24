--!strict
-- Counts the minutes each player plays, for the day's time rewards. It pauses for players who stepped away.
local Players = game:GetService("Players")
local PlayerData = require(script.Parent.PlayerData)

local PlayTime = {}

-- Seconds between counts.
local EVERY = 10
-- Someone who touched nothing for this many seconds has stepped away. Watching a fight needs no input for a while.
local AWAY_AFTER = 120

local lastSeen: { [Player]: number } = {}

-- Call when the player did something.
function PlayTime.seen(player: Player)
	lastSeen[player] = os.clock()
end

-- Counts `seconds` more for everyone who is there.
function PlayTime.count(seconds: number)
	local now = os.clock()
	for _, player in Players:GetPlayers() do
		-- Someone who just joined is there.
		local seen = lastSeen[player] or now
		lastSeen[player] = seen
		if now - seen <= AWAY_AFTER then
			-- An error for one player is logged, or the count would stop for everybody.
			xpcall(PlayerData.recordTime, function(problem)
				warn(`Counting the time of {player.UserId} failed: {debug.traceback(tostring(problem))}`)
			end, player, seconds)
		end
	end
end

function PlayTime.start()
	Players.PlayerRemoving:Connect(function(player)
		lastSeen[player] = nil
	end)
	task.spawn(function()
		while true do
			task.wait(EVERY)
			PlayTime.count(EVERY)
		end
	end)
end

return PlayTime

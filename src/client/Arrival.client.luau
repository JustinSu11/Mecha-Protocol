--!strict
-- Starts without waiting for anything. A player who was moved here from another server keeps seeing our loading screen:
-- the copy that came along goes up in place of Roblox's. LoadingScreen takes it away. It needs nothing from the game.
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local TeleportService = game:GetService("TeleportService")

-- The same as Loading.SCREEN and Loading.MOVE_MOST, which aren't here yet.
local SCREEN, MOVE_MOST = "MoveScreen", 90

local screen = TeleportService:GetArrivingTeleportGui()
-- Nobody else: a player who joins as usual sees what they always saw.
if screen and screen.Name == SCREEN then
	screen.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	ReplicatedFirst:RemoveDefaultLoadingScreen()
	-- Also when the rest of the game never starts, nobody stays behind it.
	local since = screen:GetAttribute("Since")
	local took = if type(since) == "number" then os.time() - since else 0
	task.delay(math.clamp(MOVE_MOST - took, 0, MOVE_MOST), function()
		screen:Destroy()
	end)
end

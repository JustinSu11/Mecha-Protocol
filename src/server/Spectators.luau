--!strict
-- Lets players on foot watch the live match from the seats in the hangar.
local Players = game:GetService("Players")
local Docks = require(script.Parent.Docks)
local WatchList = require(script.Parent.WatchList)

local Spectators = {}

-- Seconds between checks for mechs that are gone.
local TICK = 0.25

-- The seat each spectator sits in.
local seats: { [Player]: Seat } = {}

-- Points a spectator at a mech. Their device reads the Watching attribute: the mech's name, or "" between fights.
local function show(player: Player, step: number)
	local fighting: { string } = {}
	local roots: { [string]: BasePart } = {}
	for _, other in Players:GetPlayers() do
		local mech = Docks.piloted(other)
		local root = mech and mech.PrimaryPart
		if mech and root and mech:GetAttribute("InMatch") == true and mech:GetAttribute("Armed") == true then
			table.insert(fighting, mech.Name)
			roots[mech.Name] = root
		end
	end
	local current = player:GetAttribute("Watching")
	local name = WatchList.pick(fighting, if typeof(current) == "string" then current else "", step)
	player:SetAttribute("Watching", name or "")
	-- Loads the world around the mech instead of around the seat.
	player.ReplicationFocus = if name then roots[name] else nil
end

local function anchor(player: Player, anchored: boolean)
	local character = player.Character
	local body = character and character:FindFirstChild("HumanoidRootPart")
	if body and body:IsA("BasePart") then
		body.Anchored = anchored
	end
end

local function watchSeat(seat: Seat)
	local sitting: Player? = nil
	seat:GetPropertyChangedSignal("Occupant"):Connect(function()
		local left = sitting
		if left then
			sitting = nil
			seats[left] = nil
			left:SetAttribute("Watching", nil)
			left.ReplicationFocus = nil
			anchor(left, false)
		end
		local humanoid = seat.Occupant
		local character = humanoid and humanoid.Parent
		local player = if character and character:IsA("Model")
			then Players:GetPlayerFromCharacter(character)
			else nil
		if player then
			sitting = player
			seats[player] = seat
			-- The seat can unload on the player's device while they watch something far away.
			anchor(player, true)
			show(player, 0)
		end
	end)
end

-- Moves a spectator to the next mech (1) or the one before (-1).
function Spectators.switch(player: Player, step: number)
	if seats[player] then
		show(player, step)
	end
end

-- Takes the headset off and stands the player up.
function Spectators.leave(player: Player)
	local seat = seats[player]
	local weld = seat and seat:FindFirstChild("SeatWeld")
	if weld then
		weld:Destroy()
	end
end

function Spectators.start(yard: Model)
	local ring = yard:FindFirstChild("HangarRing")
	local folder = ring and ring:FindFirstChild("SpectatorSeats")
	assert(folder, "Missing SoloYard.HangarRing.SpectatorSeats")
	for _, item in folder:GetChildren() do
		if item:IsA("Seat") then
			watchSeat(item)
		end
	end
	Players.PlayerRemoving:Connect(function(player)
		seats[player] = nil
	end)
	task.spawn(function()
		while true do
			task.wait(TICK)
			for player in seats do
				show(player, 0)
			end
		end
	end)
end

return Spectators

--!strict
-- Lets players on foot watch the live match from the seats in the hangar.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Docks = require(script.Parent.Docks)
local WatchList = require(script.Parent.WatchList)

local Spectators = {}

-- Seconds between checks for mechs that are gone.
local TICK = 0.25
-- How long someone is held still at their dock after watching, in seconds, how often they are brought there again if
-- it didn't work, and how far from it counts as there, in studs.
local HOLD, HOME_TRIES, NEAR_HOME = 0.5, 4, 40
-- How far above a seat the middle of someone in it is, in studs.
local SITTING = 2

-- The seat each spectator sits in.
local seats: { [Player]: Seat } = {}
-- Spectators who came straight from their dock and go back there, also when the fight is over.
local visiting: { [Player]: boolean } = {}
local allSeats: { Seat } = {}
local headsets: { [Player]: Model } = {}

-- Points a spectator at a mech. Their device reads the Watching attribute: the mech's name, or "" between fights.
local function show(player: Player, step: number)
	local fighting: { string } = {}
	local roots: { [string]: BasePart } = {}
	local mechs = workspace:FindFirstChild("Mechs")
	for _, mech in if mechs then mechs:GetChildren() else {} do
		local root = if mech:IsA("Model") then mech.PrimaryPart else nil
		if root and mech:GetAttribute("InMatch") == true and mech:GetAttribute("Armed") == true then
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

-- Without the seat itself, a pilot can stay half seated and unable to walk.
local function standUp(player: Player)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.Sit = false
	end
end

local function isHome(player: Player): boolean
	local character = player.Character
	local body = character and character:FindFirstChild("HumanoidRootPart")
	local rig = Docks.rigPosition(player)
	return not rig or not body or not body:IsA("BasePart") or (body.Position - rig).Magnitude < NEAR_HOME
end

-- Brings someone from a seat back to their dock. Their own device moves their pilot, and it can undo a move from the
-- server that comes right as they get up. Held still, the server decides, and then it looks whether it worked.
local function goHome(player: Player)
	for _ = 1, HOME_TRIES do
		anchor(player, true)
		Docks.bringHome(player)
		task.wait(HOLD)
		if not player.Parent or Docks.piloted(player) or seats[player] then
			return
		end
		anchor(player, false)
		standUp(player)
		task.wait(HOLD)
		if isHome(player) or Docks.piloted(player) or seats[player] then
			return
		end
	end
	warn(`{player.UserId} couldn't be brought back from the seats`)
end

local function takeOffHeadset(player: Player)
	local headset = headsets[player]
	if headset then
		headsets[player] = nil
		headset:Destroy()
	end
end

-- The model is made in Studio. Its Root belongs at the middle of the head.
local function putOnHeadset(player: Player)
	takeOffHeadset(player)
	local model = ReplicatedStorage:FindFirstChild("Headset")
	local character = player.Character
	local head = character and character:FindFirstChild("Head")
	if not character or not head or not head:IsA("BasePart") or not model or not model:IsA("Model") then
		return
	end
	local headset = model:Clone()
	local root = headset.PrimaryPart
	if not root then
		headset:Destroy()
		return
	end
	headset:PivotTo(head.CFrame)
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = head
	weld.Part1 = root
	weld.Parent = root
	for _, part in headset:GetDescendants() do
		if part:IsA("BasePart") then
			part.Anchored = false
		end
	end
	headset.Parent = character
	headsets[player] = headset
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
			takeOffHeadset(left)
			if visiting[left] then
				visiting[left] = nil
				-- Roblox moves them out of the seat first.
				task.defer(goHome, left)
			else
				anchor(left, false)
			end
		end
		local humanoid = seat.Occupant
		local character = humanoid and humanoid.Parent
		local player = if character and character:IsA("Model") then Players:GetPlayerFromCharacter(character) else nil
		if player then
			sitting = player
			seats[player] = seat
			-- The seat can unload on the player's device while they watch something far away.
			anchor(player, true)
			putOnHeadset(player)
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

-- Puts a player on foot into any free seat. They go back to their dock afterwards.
function Spectators.sit(player: Player)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not character or not humanoid or seats[player] then
		return
	end
	for _, seat in allSeats do
		if not seat.Occupant then
			visiting[player] = true
			-- Anchored as soon as they sit, they would stay at their dock, where the seat doesn't reach.
			character:PivotTo(seat.CFrame * CFrame.new(0, seat.Size.Y / 2 + SITTING, 0))
			seat:Sit(humanoid)
			return
		end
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
			table.insert(allSeats, item)
			watchSeat(item)
		end
	end
	Players.PlayerRemoving:Connect(function(player)
		seats[player], visiting[player] = nil, nil
		takeOffHeadset(player)
	end)
	task.spawn(function()
		while true do
			task.wait(TICK)
			for player in seats do
				show(player, 0)
				if visiting[player] and player:GetAttribute("Watching") == "" then
					Spectators.leave(player)
				end
			end
		end
	end)
end

return Spectators

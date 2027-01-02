--!strict
-- Lets players on foot watch the live match from the seats in the hangar.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Docks = require(script.Parent.Docks)
local FriendsHere = require(script.Parent.FriendsHere)
local Squads = require(script.Parent.Squads)
local WatchList = require(script.Parent.WatchList)
local WreckSpot = require(script.Parent.WreckSpot)

local Spectators = {}

-- Seconds between checks for mechs that are gone.
local TICK = 0.25
-- How long someone is held still at their dock after watching, in seconds, how often they are brought there again if
-- it didn't work, and how far from it counts as there, in studs.
local HOLD, HOME_TRIES, NEAR_HOME = 0.5, 4, 40
-- How long someone may take to be in the seat they sit down in, in seconds, and how close is there, in studs.
local SIT_WITHIN, IN_SEAT = 1, 0.1
-- About how far above a seat the middle of someone in it is, in studs. Roblox moves them exactly into it.
local SITTING = 2
-- How long a seat takes nobody after someone who walked into it got up, in seconds.
local WALK_OFF = 6
-- How long the ground around a watched mech may take to load, in seconds.
local GROUND_WITHIN = 5

-- The seat each spectator sits in.
local seats: { [Player]: Seat } = {}
-- Spectators who came straight from their dock and go back there, also when the fight is over.
local visiting: { [Player]: boolean } = {}
-- `check` looks who sits in it now.
local allSeats: { { seat: Seat, check: () -> () } } = {}
local headsets: { [Player]: Model } = {}
-- The mech that each spectator's device keeps loaded.
local kept: { [Player]: Model } = {}
-- Whether the ground around that mech is on their device too, or took too long.
local hasGround: { [Player]: boolean } = {}
-- Where the mech they watch was at the last check.
local seenAt: { [Player]: Vector3 } = {}
-- Tells when it is destroyed.
local gone: { [Player]: RBXScriptConnection } = {}

-- Keeps the watched mech on the spectator's device, however far away it fights, and lets the one before unload again.
-- Moving the focus alone often never loads a mech 5,000 studs away. Returns whether it is another mech than before.
local function keep(player: Player, mech: Model?): boolean
	local before = kept[player]
	if before == mech then
		return false
	end
	if before and before.Parent then
		before:RemovePersistentPlayer(player)
	end
	kept[player] = mech
	hasGround[player] = false
	if gone[player] then
		gone[player]:Disconnect()
		gone[player] = nil
	end
	local root = mech and mech.PrimaryPart
	if mech and root then
		mech.ModelStreamingMode = Enum.ModelStreamingMode.PersistentPerPlayer
		mech:AddPersistentPlayer(player)
		-- The ground around it comes first, too. This waits until it is there.
		task.spawn(function()
			local ok, problem = pcall(player.RequestStreamAroundAsync, player, root.Position, GROUND_WITHIN)
			if not ok then
				warn(`The arena around a watched mech didn't load for {player.UserId}: {problem}`)
			end
			if kept[player] == mech then
				hasGround[player] = true
			end
		end)
	end
	return true
end

-- Points a spectator at a mech. Their device reads the Watching attribute: the mech's name, or "" between fights.
local function show(player: Player, step: number)
	local fighting: { string } = {}
	local roots: { [string]: BasePart } = {}
	local models: { [string]: Model } = {}
	-- Whom the spectator sees first: a squadmate, or else a friend.
	local closeness: { [string]: number } = {}
	local squad = Squads.side(player)
	local mechs = workspace:FindFirstChild("Mechs")
	for _, mech in if mechs then mechs:GetChildren() else {} do
		local root = if mech:IsA("Model") then mech.PrimaryPart else nil
		if
			root
			and mech:IsA("Model")
			and mech:GetAttribute("InMatch") == true
			and mech:GetAttribute("Armed") == true
		then
			table.insert(fighting, mech.Name)
			roots[mech.Name], models[mech.Name] = root, mech
			local pilot = Players:GetPlayerByUserId(tonumber(mech.Name) or 0)
			if mech:GetAttribute("Squad") == squad then
				closeness[mech.Name] = 1
			elseif pilot and FriendsHere.are(player, pilot) then
				closeness[mech.Name] = 2
			end
		end
	end
	local current = player:GetAttribute("Watching")
	local watched = if typeof(current) == "string" then current else ""
	local name = WatchList.pick(fighting, watched, step, closeness)
	local mech = if name then models[name] else nil
	local isNew = keep(player, mech)
	if isNew and mech then
		-- Right away, not at the next check: without the mech that the world loads around, Roblox stops the device. That took up
		-- to 1.1 seconds, in Studio on 2026-12-25.
		gone[player] = mech.AncestryChanged:Connect(function()
			if seats[player] then
				show(player, 0)
			end
		end)
	end
	-- The mech they watch was destroyed. Their view stays at its wreck until the ground around the next one is there. Moving
	-- right away showed that mech on nothing, and Roblox stopped the device for up to 3.5 seconds, in Studio on 2026-12-25.
	-- Someone who presses a button gets there at once.
	local place = seenAt[player]
	if name and name ~= watched and watched ~= "" and step == 0 and place and not hasGround[player] then
		if isNew then
			WreckSpot.hold(player, place)
		end
		return
	end
	player:SetAttribute("Watching", name or "")
	-- Loads the world around the mech instead of around the seat.
	local root = if name then roots[name] else nil
	player.ReplicationFocus = root
	seenAt[player] = if root then root.Position else nil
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

-- The seat can unload on the player's device while they watch something far away, so they are held still. Before they
-- are really in the seat, that would hold them at their dock or a few steps in front of it.
local function holdIn(player: Player, seat: Seat)
	local ends = os.clock() + SIT_WITHIN
	repeat
		task.wait()
		local weld = seat:FindFirstChild("SeatWeld")
		local body = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		if weld and weld:IsA("Weld") and body and body:IsA("BasePart") then
			local place = seat.CFrame * weld.C0 * weld.C1:Inverse()
			if (body.Position - place.Position).Magnitude < IN_SEAT then
				break
			end
		end
	until seats[player] ~= seat or os.clock() > ends
	if seats[player] == seat then
		anchor(player, true)
	end
end

local function watchSeat(seat: Seat)
	local sitting: Player? = nil
	local function check()
		local humanoid = seat.Occupant
		local character = humanoid and humanoid.Parent
		local player = if character and character:IsA("Model") then Players:GetPlayerFromCharacter(character) else nil
		local left = sitting
		if player == left then
			return
		end
		sitting = player
		if left then
			seats[left] = nil
			left:SetAttribute("Watching", nil)
			left.ReplicationFocus = nil
			keep(left, nil)
			takeOffHeadset(left)
			if visiting[left] then
				visiting[left] = nil
				-- Roblox moves them out of the seat first.
				task.defer(goHome, left)
			else
				anchor(left, false)
				-- They stand in the seat, and Roblox would sit them down again before they can walk off.
				seat.Disabled = true
				task.delay(WALK_OFF, function()
					seat.Disabled = false
				end)
			end
		end
		if player then
			seats[player] = seat
			task.spawn(holdIn, player, seat)
			putOnHeadset(player)
			show(player, 0)
		end
	end
	seat:GetPropertyChangedSignal("Occupant"):Connect(check)
	table.insert(allSeats, { seat = seat, check = check })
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
	for _, item in allSeats do
		local seat = item.seat
		if not seat.Occupant and not seat.Disabled then
			visiting[player] = true
			-- The seat is far from their dock.
			character:PivotTo(seat.CFrame * CFrame.new(0, seat.Size.Y / 2 + SITTING, 0))
			seat:Sit(humanoid)
			-- Roblox only says so a moment later, and until then the player could still get into their mech.
			item.check()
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
			watchSeat(item)
		end
	end
	Players.PlayerRemoving:Connect(function(player)
		seats[player], visiting[player], kept[player] = nil, nil, nil
		hasGround[player], seenAt[player] = nil, nil
		if gone[player] then
			gone[player]:Disconnect()
			gone[player] = nil
		end
		takeOffHeadset(player)
	end)
	task.spawn(function()
		while true do
			task.wait(TICK)
			for player in seats do
				-- An error for one spectator is logged, or nobody's view would follow the fight anymore.
				xpcall(function()
					show(player, 0)
					if visiting[player] and player:GetAttribute("Watching") == "" then
						Spectators.leave(player)
					end
				end, function(problem)
					warn(`Spectating for {player.UserId} failed: {debug.traceback(tostring(problem))}`)
				end)
			end
		end
	end)
end

return Spectators

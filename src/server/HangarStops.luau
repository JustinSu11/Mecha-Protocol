--!strict
-- Takes players on foot to the stops placed around the hangar and to the docks of friends and squadmates, because the
-- ring is too wide to walk.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Visits = require(ReplicatedStorage.Shared.Visits)
local Docks = require(script.Parent.Docks)
local FriendsHere = require(script.Parent.FriendsHere)
local Squads = require(script.Parent.Squads)

local HangarStops = {}

-- From the floor to the middle of a pilot.
local STANDING_HEIGHT = 3

local stops: { [string]: BasePart } = {}

-- Returns the names of the stops. A map without any still has the player's own dock.
function HangarStops.start(yard: Model): { string }
	local names: { string } = {}
	local ring = yard:FindFirstChild("HangarRing")
	local folder = ring and ring:FindFirstChild("TravelStops")
	for _, plate in if folder then folder:GetChildren() else {} do
		if plate:IsA("BasePart") then
			stops[plate.Name] = plate
			table.insert(names, plate.Name)
		end
	end
	table.sort(names)
	return names
end

-- Whether a player is on foot in the hangar and free to be moved.
function HangarStops.canTravel(player: Player): boolean
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	-- Spectators are held in their seat until they leave it.
	return Docks.isDocked(player) and humanoid ~= nil and humanoid.Health > 0 and player:GetAttribute("Watching") == nil
end

function HangarStops.goHome(player: Player)
	if HangarStops.canTravel(player) then
		Docks.bringHome(player)
	end
end

local function isCompany(player: Player, other: Player): boolean
	return other ~= player and (FriendsHere.are(player, other) or Squads.together(player, other))
end

-- The user IDs of the friends and squadmates whose docks the player can go to, in the order of the Travel menu.
function HangarStops.company(player: Player): { number }
	local own = Docks.homeOf(player)
	if not own then
		return {}
	end
	local people: { Visits.Person } = {}
	for _, other in Players:GetPlayers() do
		local at = if isCompany(player, other) then Docks.homeOf(other) else nil
		if at then
			table.insert(people, { id = other.UserId, at = at, isFriend = FriendsHere.are(player, other) })
		end
	end
	return Visits.list(own, people)
end

-- Whether a mech stands over this spot, such as one on its way out of the next dock.
local function isUnderMech(at: Vector3): boolean
	local mechs = workspace:FindFirstChild("Mechs")
	for _, mech in if mechs then mechs:GetChildren() else {} do
		if mech:IsA("Model") then
			local frame, size = mech:GetBoundingBox()
			local beside = frame:PointToObjectSpace(at)
			if math.abs(beside.X) < size.X / 2 and math.abs(beside.Z) < size.Z / 2 then
				return true
			end
		end
	end
	return false
end

-- Takes a pilot a few steps in front of the rig of a friend or squadmate, facing it.
function HangarStops.visit(player: Player, userId: number)
	local other = Players:GetPlayerByUserId(userId)
	if not other or not isCompany(player, other) or not HangarStops.canTravel(player) then
		return
	end
	local rig = Docks.rigFrame(other)
	if not rig then
		return
	end
	local streamed, problem = pcall(function()
		player:RequestStreamAroundAsync(rig.Position, 5)
	end)
	if not streamed then
		warn(`Could not load a friend's dock early: {problem}`)
	end
	-- A lot can happen while that loads: either one can leave, and they can stop being squadmates.
	local character = player.Character
	local frame = Docks.rigFrame(other)
	if not character or not frame or not isCompany(player, other) or not HangarStops.canTravel(player) then
		return
	end
	-- A little to the side, so pilots who arrive together don't stand inside each other.
	local side = (math.random() - 0.5) * 6
	for _, steps in Visits.STEPS do
		-- The rig's marker is already at the height of a pilot's middle.
		local at = frame:PointToWorldSpace(Vector3.new(side, 0, -steps))
		if not isUnderMech(at) then
			character:PivotTo(CFrame.lookAt(at, at - frame.LookVector))
			return
		end
	end
end

function HangarStops.go(player: Player, name: string)
	local plate = stops[name]
	if not plate or not HangarStops.canTravel(player) then
		return
	end
	local streamed, problem = pcall(function()
		player:RequestStreamAroundAsync(plate.Position, 5)
	end)
	if not streamed then
		warn(`Could not load {name} early: {problem}`)
	end
	-- A lot can happen while that loads.
	local character = player.Character
	if not character or not HangarStops.canTravel(player) then
		return
	end
	-- Somewhere on the plate, so players who arrive together don't stand inside each other.
	local x, z = (math.random() - 0.5) * plate.Size.X, (math.random() - 0.5) * plate.Size.Z
	character:PivotTo(plate.CFrame * CFrame.new(x, plate.Size.Y / 2 + STANDING_HEIGHT, z))
end

return HangarStops

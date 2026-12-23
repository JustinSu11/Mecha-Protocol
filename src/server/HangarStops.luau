--!strict
-- Takes players on foot to the stops placed around the hangar, because the ring is too wide to walk.
local Docks = require(script.Parent.Docks)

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
	-- Spectators are held in their seat until they leave it, and riders on the Getaway until they hop off.
	return Docks.isDocked(player)
		and humanoid ~= nil
		and humanoid.Health > 0
		and player:GetAttribute("Watching") == nil
		and player:GetAttribute("Riding") == nil
end

function HangarStops.goHome(player: Player)
	if HangarStops.canTravel(player) then
		Docks.bringHome(player)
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

--!strict
-- Turns weapons on for mechs inside a practice arena or the hangar's yard, and off again with a full repair when they
-- leave. Practice gives no rewards, because Fights only counts mechs in a match. What mechs may do to each other there
-- is up to MechHealth.mayHurt.
local Players = game:GetService("Players")
local Bounds = require(script.Parent.Bounds)
local ClearSpot = require(script.Parent.ClearSpot)
local Funnels = require(script.Parent.Funnels)
local MechHealth = require(script.Parent.MechHealth)

local Practice = {}

-- Seconds between checks.
local TICK = 0.1

-- How far the yard reaches below its middle, so that uneven ground is still in it.
local YARD_BELOW = 50
-- Where a mech or a target is put in the yard: a square this wide, its middle this far in from the yard's edge, on the
-- side of the player's dock.
local SPOT_WIDE, SPOT_IN = 800, 600

-- The invisible box that fills each practice arena, by the arena's name.
local zones: { [string]: BasePart } = {}
-- The round yard in the middle of the hangar, if the map has one.
local round: { middle: Vector3, radius: number, height: number }? = nil

local function list(vector: Vector3): { number }
	return { vector.X, vector.Y, vector.Z }
end

local function axesOf(zone: BasePart): { { number } }
	local frame = zone.CFrame
	return { list(frame.RightVector), list(frame.UpVector), list(-frame.LookVector) }
end

-- Where a point is from the middle of the zone, along the zone's own axes.
local function placeIn(zone: BasePart, point: Vector3): { number }
	local middle = zone.Position
	return Bounds.along({ point.X - middle.X, point.Y - middle.Y, point.Z - middle.Z }, axesOf(zone))
end

local function contains(zone: BasePart, position: Vector3): boolean
	return Bounds.contains(placeIn(zone, position), list(zone.Size))
end

-- Where a point is from the middle of the yard.
local function fromMiddle(middle: Vector3, point: Vector3): { number }
	return { point.X - middle.X, point.Y - middle.Y, point.Z - middle.Z }
end

local function placeAt(position: Vector3): string?
	for name, zone in zones do
		if contains(zone, position) then
			return name
		end
	end
	local yard = round
	if yard and Bounds.inRound(fromMiddle(yard.middle, position), yard.radius, -YARD_BELOW, yard.height) then
		return MechHealth.YARD
	end
	return nil
end

-- Arms a mech that came into a practice arena or the yard, or disarms and restores one that left.
local function move(mech: Model, inside: string?)
	mech:SetAttribute("Practice", inside)
	mech:SetAttribute("Armed", inside ~= nil)
	if not inside then
		-- More than enough of both to restore any mech at once.
		MechHealth.repair(mech, 1e5, 1e6)
	end
	MechHealth.newFight(mech)
end

local function update(player: Player, mech: Model)
	-- The match decides about weapons once a mech is in it. One that was taken into it straight from here first leaves,
	-- or nothing could hurt it there.
	if mech:GetAttribute("InMatch") == true then
		if mech:GetAttribute("Practice") ~= nil then
			move(mech, nil)
		end
		return
	end
	local inside = placeAt(mech:GetPivot().Position)
	if inside == mech:GetAttribute("Practice") then
		return
	end
	Funnels.went(player, if inside then "Practice arena" else "Hangar")
	move(mech, inside)
end

-- Cuts a shot off where it would leave the shooter's practice arena or the yard. Returns nothing if it starts outside.
-- Shots in a match aren't changed.
function Practice.limit(mech: Model, from: Vector3, path: Vector3): Vector3?
	local name = mech:GetAttribute("Practice")
	local yard = round
	if yard and name == MechHealth.YARD then
		local start = fromMiddle(yard.middle, from)
		if not Bounds.inRound(start, yard.radius, -YARD_BELOW, yard.height) then
			return nil
		end
		return path * Bounds.shareInRound(start, list(path), yard.radius, -YARD_BELOW, yard.height)
	end
	local zone = if typeof(name) == "string" then zones[name] else nil
	if not zone then
		return path
	elseif not contains(zone, from) then
		return nil
	end
	return path * Bounds.shareInside(placeIn(zone, from), Bounds.along(list(path), axesOf(zone)), list(zone.Size))
end

-- The middle of the hangar's round yard and how far it reaches, or nothing on a map without one.
function Practice.yard(): (Vector3?, number?)
	if round then
		return round.middle, round.radius
	end
	return nil, nil
end

-- Where to put a mech or a target for a player at `position`, and the name of that place: the yard's side that is
-- nearest, or without a yard the practice arena that is nearest.
function Practice.nearest(position: Vector3): (ClearSpot.Place, string)
	local yard = round
	if yard then
		local flat = Vector3.new(position.X - yard.middle.X, 0, position.Z - yard.middle.Z)
		local way = if flat.Magnitude > 0.01 then flat.Unit else Vector3.xAxis
		local center = yard.middle + way * math.max(yard.radius - SPOT_IN, 0) + Vector3.yAxis * (yard.height / 2)
		local size = Vector3.new(SPOT_WIDE, yard.height, SPOT_WIDE)
		return { CFrame = CFrame.lookAt(center, center + way), Position = center, Size = size }, MechHealth.YARD
	end
	local best: BasePart? = nil
	local bestName, least = "", math.huge
	for name, zone in zones do
		local distance = (zone.Position - position).Magnitude
		if distance < least then
			best, bestName, least = zone, name, distance
		end
	end
	assert(best, "The map has no practice arena")
	return { CFrame = best.CFrame, Position = best.Position, Size = best.Size }, bestName
end

-- `mechOf` says which mech a player is piloting.
function Practice.start(yard: Model, mechOf: (Player) -> Model?)
	local ring = yard:FindFirstChild("HangarRing")
	local radius = ring and ring:GetAttribute("YardRadius")
	local height = ring and ring:GetAttribute("YardHeight")
	if typeof(radius) == "number" and typeof(height) == "number" then
		local middle = yard:GetAttribute("HangarMiddle")
		round = {
			middle = if typeof(middle) == "Vector3" then middle else yard:GetPivot().Position,
			radius = radius,
			height = height,
		}
	end
	local folder = ring and ring:FindFirstChild("PracticeArenas")
	assert(folder or round, "Missing SoloYard.HangarRing.PracticeArenas")
	for _, arena in if folder then folder:GetChildren() else {} do
		local zone = arena:FindFirstChild("Zone")
		assert(zone and zone:IsA("BasePart"), `Missing Zone in {arena.Name}`)
		zones[arena.Name] = zone
	end
	task.spawn(function()
		while true do
			task.wait(TICK)
			for _, player in Players:GetPlayers() do
				local mech = mechOf(player)
				if mech then
					-- An error for one player is logged, or the practice arenas would stop for everybody.
					xpcall(update, function(problem)
						warn(
							`The practice arena check for {player.UserId} failed: {debug.traceback(tostring(problem))}`
						)
					end, player, mech)
				end
			end
		end
	end)
end

return Practice

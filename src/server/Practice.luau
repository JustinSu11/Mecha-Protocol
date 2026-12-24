--!strict
-- Turns weapons on for mechs inside a practice arena, and off again with a full repair when they leave.
-- Practice gives no rewards, because Fights only counts mechs in a match.
local Players = game:GetService("Players")
local Bounds = require(script.Parent.Bounds)
local Funnels = require(script.Parent.Funnels)
local MechHealth = require(script.Parent.MechHealth)

local Practice = {}

-- Seconds between checks.
local TICK = 0.1

-- The invisible box that fills each practice arena, by the arena's name.
local zones: { [string]: BasePart } = {}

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

local function update(player: Player, mech: Model)
	-- The match decides about weapons once a mech is in it.
	if mech:GetAttribute("InMatch") == true then
		return
	end
	local position = mech:GetPivot().Position
	local inside: string? = nil
	for name, zone in zones do
		if contains(zone, position) then
			inside = name
			break
		end
	end
	if inside == mech:GetAttribute("Practice") then
		return
	end
	mech:SetAttribute("Practice", inside)
	mech:SetAttribute("Armed", inside ~= nil)
	Funnels.went(player, if inside then "Practice arena" else "Hangar")
	if not inside then
		-- More than enough of both to restore any mech at once.
		MechHealth.repair(mech, 1e5, 1e6)
	end
	MechHealth.newFight(mech)
end

-- Cuts a shot off where it would leave the shooter's practice arena. Returns nothing if it starts outside.
-- Shots in a match aren't changed.
function Practice.limit(mech: Model, from: Vector3, path: Vector3): Vector3?
	local name = mech:GetAttribute("Practice")
	local zone = if typeof(name) == "string" then zones[name] else nil
	if not zone then
		return path
	elseif not contains(zone, from) then
		return nil
	end
	return path * Bounds.shareInside(placeIn(zone, from), Bounds.along(list(path), axesOf(zone)), list(zone.Size))
end

-- The practice arena nearest to a position: the box that fills it, and its name.
function Practice.nearest(position: Vector3): (BasePart, string)
	local best: BasePart? = nil
	local bestName, least = "", math.huge
	for name, zone in zones do
		local distance = (zone.Position - position).Magnitude
		if distance < least then
			best, bestName, least = zone, name, distance
		end
	end
	assert(best, "The map has no practice arena")
	return best, bestName
end

-- `mechOf` says which mech a player is piloting.
function Practice.start(yard: Model, mechOf: (Player) -> Model?)
	local ring = yard:FindFirstChild("HangarRing")
	local folder = ring and ring:FindFirstChild("PracticeArenas")
	assert(folder, "Missing SoloYard.HangarRing.PracticeArenas")
	for _, arena in folder:GetChildren() do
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

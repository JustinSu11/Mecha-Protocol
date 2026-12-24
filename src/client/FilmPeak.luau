--!strict
-- A rock high above the clouds at dawn, only on this device: the place where a mech fires its new part in the crate film.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local FilmStage = require(script.Parent:WaitForChild("FilmStage"))

local FilmPeak = {}

export type Peak = {
	frame: CFrame, -- the middle of the flat top. Its look direction (-Z) points toward the moon
	folder: Folder,
	at: (x: number, y: number, z: number) -> Vector3, -- a point of the place
	sun: (from: Vector3) -> (), -- where the sunlight comes from, seen from `frame`
	turn: (degrees: number) -> (), -- how far the painted sky has turned to the left
	tune: (stops: number, light: number) -> (), -- how much brighter the picture is, in stops, and the share of sunlight
	destroy: () -> (),
}

local V, CF, turned = Vector3.new, CFrame.new, CFrame.Angles
-- Half of the room the rock needs, in studs, and how far down it goes.
local WIDE, DEEP, HIGH = 256, 260, 60
local SCRAP = 46

-- The slabs of rock: where the middle of each top is, how big it is, and how it leans, in degrees.
type Slab = { x: number, y: number, z: number, size: Vector3, lean: Vector3 }
local function slabs(): { Slab }
	local list: { Slab } = {
		-- Flat ground for the mech, and a prow that points at the moon.
		{ x = 0, y = 0, z = 20, size = V(150, 200, 150), lean = V(0, 12, 0) },
		{ x = 4, y = 0, z = -62, size = V(84, 120, 110), lean = V(0, -6, 0) },
		{ x = 0, y = -5, z = -122, size = V(52, 70, 70), lean = V(-7, 9, 0) },
	}
	local random = Random.new(11)
	for index = 1, 30 do
		local a = index / 30 * math.pi * 2 + random:NextNumber(-0.1, 0.1)
		local far = random:NextNumber(74, 104)
		table.insert(list, {
			x = math.sin(a) * far,
			y = random:NextNumber(-34, 5),
			z = 14 - math.cos(a) * far * 1.05,
			size = V(random:NextNumber(26, 54), random:NextNumber(110, 200), random:NextNumber(26, 54)),
			lean = V(random:NextNumber(-13, 13), random:NextNumber(0, 90), random:NextNumber(-13, 13)),
		})
	end
	return list
end

-- Which clock and latitude let the sun shine from `way`. Only the engine knows, so it tries them all. Nothing is drawn meanwhile.
local function hourOf(way: Vector3): (number, number)
	local clock, latitude = Lighting.ClockTime, Lighting.GeographicLatitude
	local best, hour, tilt = -math.huge, 9, 0
	for one = 6.4, 17.6, 0.2 do
		for other = -80, 80, 5 do
			Lighting.ClockTime, Lighting.GeographicLatitude = one, other
			local close = Lighting:GetSunDirection():Dot(way)
			if close > best then
				best, hour, tilt = close, one, other
			end
		end
	end
	Lighting.ClockTime, Lighting.GeographicLatitude = clock, latitude
	return hour, tilt
end

-- `suns` are all the directions that the film will ask for.
function FilmPeak.new(isLight: boolean, suns: { Vector3 }): Peak
	local frame = FilmStage.middle()
	local hours: { [Vector3]: { number } } = {}
	for _, from in suns do
		hours[from] = { hourOf(frame:VectorToWorldSpace(from.Unit)) }
	end

	local folder = Instance.new("Folder")
	folder.Name = "FilmPeak"
	local undo: { () -> () } = {}
	local function destroy()
		FilmKit.undo(undo)
		folder:Destroy()
		-- Last, so the hangar's light only goes on once everything is back.
		Lighting:SetAttribute("FilmStage", nil)
	end

	local peak: Peak = {
		frame = frame,
		folder = folder,
		at = function(x: number, y: number, z: number): Vector3
			return (frame * CF(x, y, z)).Position
		end,
		sun = function() end,
		turn = function() end,
		tune = function() end,
		destroy = destroy,
	}
	local worked, problem = pcall(function()
		Lighting:SetAttribute("FilmStage", true)
		local sky, tune, sun = FilmStage.light(undo)
		sky("Dawn")
		peak.tune = tune
		local dawn = Lighting:FindFirstChildOfClass("Sky")
		if dawn then
			local rests = dawn.SkyboxOrientation
			peak.turn = function(degrees: number)
				dawn.SkyboxOrientation = rests + V(0, degrees, 0)
			end
		end
		peak.sun = function(from: Vector3)
			local hour = hours[from]
			sun(hour[1], hour[2])
		end

		local terrain = workspace.Terrain
		local corner = frame.Position
		local region = Region3.new(corner - V(WIDE, DEEP, WIDE), corner + V(WIDE, HIGH, WIDE)):ExpandToGrid(4)
		table.insert(undo, function()
			terrain:FillRegion(region, 4, Enum.Material.Air)
		end)
		for _, slab in slabs() do
			local lean = turned(math.rad(slab.lean.X), math.rad(slab.lean.Y), math.rad(slab.lean.Z))
			terrain:FillBlock(
				frame * CF(slab.x, slab.y, slab.z) * lean * CF(0, -slab.size.Y / 2, 0),
				slab.size,
				Enum.Material.Basalt
			)
		end

		-- Scrap around the edge, because the game's world is a junkyard.
		local yard = ReplicatedStorage:FindFirstChild("FilmYard")
		local scrap = yard and yard:FindFirstChild("Scrap")
		local kinds = if scrap then scrap:GetChildren() else {}
		table.sort(kinds, function(a: Instance, b: Instance): boolean
			return a.Name < b.Name
		end)
		local random = Random.new(5)
		for index = 1, if #kinds > 0 then SCRAP // (if isLight then 2 else 1) else 0 do
			local piece = kinds[random:NextInteger(1, #kinds)]:Clone()
			if piece:IsA("BasePart") then
				-- All around, but not in front, where the cameras look from below.
				local a = math.pi + (index / SCRAP * 2 - 1) * 2.2
				local far = random:NextNumber(70, 92)
				piece.Anchored = true
				piece.CanCollide, piece.CanQuery, piece.CanTouch = false, false, false
				if piece.Material == Enum.Material.Neon then
					piece.Material, piece.Color = Enum.Material.Metal, Color3.fromHex("1C212C")
				end
				piece.Size *= random:NextNumber(8, 24) / math.max(piece.Size.X, piece.Size.Y, piece.Size.Z)
				piece.CFrame = frame
					* CF(math.sin(a) * far, random:NextNumber(-6, 2), 16 - math.cos(a) * far)
					* turned(random:NextNumber(0, 6.28), random:NextNumber(0, 6.28), 0)
				piece.Parent = folder
			end
		end
		folder.Parent = workspace
	end)
	if not worked then
		destroy()
		error(problem, 0)
	end
	return peak
end

return FilmPeak

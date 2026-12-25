-- The wall of the closing arena on a player's screen (docs/DESIGN.md, "The arena closes in"): a see-through wall taller
-- than any mech and a line on the ground at the edge. Players see and shoot through it, and nothing is made anew while
-- it moves.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local ArenaClose = require("../src/shared/ArenaClose")

local Vector3, CFrame, Enum = roblox.Vector3, roblox.CFrame, roblox.Enum

local beat: (number) -> () = nil
local now = 1000
local made: { any } = {}
local mechs = {}
local mech: any = { inMatch = true }
function mech:GetAttribute(): boolean
	return self.inMatch
end
function mechs:FindFirstChild()
	return mech
end
local attributes: { [string]: any } = {}
local state = {}
function state:GetAttribute(name: string)
	return attributes[name]
end
local camera = { CFrame = CFrame.new(1500, 100, 0) }
-- The height of the ground at a place, or nothing where there is no terrain.
local hills: ((x: number, z: number) -> number)? = nil
local workspace = {
	CurrentCamera = camera,
	Terrain = {},
	WaitForChild = function()
		return mechs
	end,
	Raycast = function(_, from, way)
		if not hills then
			return nil
		end
		local height = hills(from.X, from.Z)
		local isHit = height <= from.Y and height >= from.Y + way.Y
		local east, south = hills(from.X + 0.5, from.Z) - height, hills(from.X, from.Z + 0.5) - height
		local normal = Vector3.new(-2 * east, 1, -2 * south).Unit
		return if isHit then { Position = Vector3.new(from.X, height, from.Z), Normal = normal } else nil
	end,
	GetServerTimeNow = function()
		return now
	end,
	BulkMoveTo = function(_, parts, frames)
		for at, part in parts do
			part.CFrame = frames[at]
		end
	end,
}
local player = {
	UserId = 7,
	GetAttribute = function()
		return nil
	end,
}
local folder: any = nil
local services: { [string]: any } = {
	Players = { LocalPlayer = player },
	ReplicatedStorage = {
		WaitForChild = function(_, name)
			if name == "MatchState" then
				return state
			end
			return {
				WaitForChild = function(_, module)
					return module
				end,
			}
		end,
	},
	RunService = {
		Heartbeat = {
			Connect = function(_, run)
				beat = run
			end,
		},
	},
}
local module = luau.load(fs.readFile("src/client/ArenaEdge.luau"), {
	injectGlobals = true,
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		workspace = workspace,
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		require = function(name)
			if name == "ArenaClose" then
				return ArenaClose
			end
			local white = roblox.Color3.new(1, 1, 1)
			return { colors = { warn = white, head = white, ink = white } }
		end,
		Color3 = roblox.Color3,
		Vector3 = Vector3,
		CFrame = CFrame,
		Enum = Enum,
		RaycastParams = {
			new = function()
				return {}
			end,
		},
		Instance = {
			new = function(class)
				local item: any = { class = class }
				if class == "Folder" then
					folder = item
				else
					item.Size, item.CFrame = Vector3.zero, CFrame.identity
					table.insert(made, item)
				end
				return item
			end,
		},
	},
})()
module.start()

local function tick()
	beat(0.2)
end
tick()
assert(folder.Parent == nil, "nothing before the circle")
attributes.CloseMiddle = Vector3.new(0, 0, 0)
attributes.CloseStart, attributes.CloseFinal, attributes.CloseMovesAt = 1600, 700, 1000
tick()
assert(folder.Parent == workspace)
local count = #made
assert(count > 0 and count <= 450, `{count} parts are too many for a phone`)
for _, part in made do
	assert(part.Anchored and part.CanCollide == false and part.CanQuery == false and part.CanTouch == false)
	assert(part.CastShadow == false)
end

-- The outermost reach of the wall and the line is the radius, and the wall is see-through and taller than a mech of 330.
local function check(radius: number)
	local high, ground = 0, 0
	for _, part in made do
		local at = part.CFrame.Position
		local out = math.sqrt(at.X ^ 2 + at.Z ^ 2)
		assert(out <= radius + 1 and out >= radius * 0.99 - 1, `a part is {out} out, not at {radius}`)
		if part.Size.Y >= 330 and part.Size.X > 20 then
			assert(part.Transparency > 0.3, "the wall is see-through")
			high = math.max(high, at.Y + part.Size.Y / 2)
		end
		if at.Y < 20 then
			ground += 1
		end
	end
	assert(high >= 400, "taller than any mech")
	assert(ground > 100, "a line on the ground all the way round")
end
check(1600)
-- Half way through the 90 seconds it moves.
now = 1045
tick()
check(1150)
now = 1200
tick()
check(700)
assert(#made == count, "parts are moved, never made again")

-- In the running game on 2026-12-24 the wall turned the whole view yellow once it was near, or between the camera and
-- the player's mech, which can be 320 studs apart. Up close it is almost clear, and its posts too, because one of them
-- stood right in the crosshair. From the middle of the smallest circle it is all around the view, 700 studs away, and
-- colored the sky and the ground behind it yellow in the second try. So only the posts and the line show it there.
local function look(eye: any)
	camera.CFrame = CFrame.new(eye)
	tick()
	local close, distant = 0, 0
	for _, part in made do
		if part.Size.Y >= 330 then
			local from = part.CFrame:PointToObjectSpace(eye)
			local away = Vector3.new(math.max(math.abs(from.X) - part.Size.X / 2, 0), 0, from.Z).Magnitude
			if away <= 320 then
				close += 1
				assert(part.Transparency >= 0.9, `a piece {away} studs away is only {part.Transparency} see-through`)
				assert(part.Transparency < 1, "the wall is gone up close")
			elseif away >= 1000 then
				distant += 1
				assert(part.Transparency < 0.85, `the wall can't be seen from {away} studs`)
			end
		end
	end
	assert(close > 0 and distant > 0, `{close} pieces close to the camera and {distant} far away`)
	-- The line on the ground says where the edge is, however close it is.
	for _, part in made do
		if part.Size.Y < 10 and part.CFrame.Position.Y < 20 then
			assert(part.Transparency == 0, "the line on the ground fades")
		end
	end
end
look(Vector3.new(650, 120, 0))
look(Vector3.new(0, 200, 900))
look(Vector3.new(-700, 120, 0))
camera.CFrame = CFrame.new(0, 100, 0)
tick()
for _, part in made do
	if part.Size.Y >= 330 and part.Size.X > 20 then
		assert(part.Transparency >= 0.87, `the wall colors the whole view: {part.Transparency}`)
	else
		assert(part.Transparency < 0.7, "the posts and the line don't show the wall from the middle")
	end
end
camera.CFrame = CFrame.new(1500, 100, 0)

-- The new arena's ground goes from 450 studs under its floor to 750 above it, with slopes of 30 degrees that mechs climb.
-- There the wall is still taller than the biggest mech (330 studs) wherever that stands, reaches into the ground, and the
-- line by the camera lies on the ground instead of in the air or inside a hill.
local function height(x: number, z: number): number
	return 150 + 300 * math.sin(x / 520) + 300 * math.cos(z / 520)
end
hills = height
attributes.CloseMiddle = Vector3.new(16200, 0, 0)
attributes.CloseStart, attributes.CloseMovesAt = 6000, now + 100
for _, turn in { 0, 1.7, 3.1, 4.4 } do
	local x, z = 16200 + 5900 * math.cos(turn), 5900 * math.sin(turn)
	camera.CFrame = CFrame.new(x, height(x, z) + 100, z)
	tick()
	local near = 0
	for _, part in made do
		local at = part.CFrame.Position
		local out = math.sqrt((at.X - 16200) ^ 2 + at.Z ^ 2)
		assert(out <= 6001 and out >= 5940, `a part is {out} out, not at 6000`)
		if part.Size.Y >= 330 and part.Size.X > 20 then
			for _, side in { -0.5, 0, 0.5 } do
				local spot = part.CFrame:PointToWorldSpace(Vector3.new(part.Size.X * side, 0, 0))
				local floor = height(spot.X, spot.Z)
				assert(spot.Y + part.Size.Y / 2 >= floor + 330, "a mech looks over the wall")
				assert(spot.Y - part.Size.Y / 2 <= floor, "a gap under the wall")
			end
		elseif part.Size.Y < 6 then
			local above = at.Y - height(at.X, at.Z)
			assert(math.abs(above) <= 8, `the line is {above} studs off the ground`)
			near += if (at - camera.CFrame.Position).Magnitude < 1000 then 1 else 0
		end
	end
	assert(near >= 30, `only {near} pieces of the line are near the camera`)
end
assert(#made == count, "parts are moved, never made again")

-- In the new arena on 2026-12-25 the line broke up on cliffs: its pieces went straight from the foot to the top, up to 195
-- studs over the ground or 55 inside it. By the camera it has to lie on the ground there too, and on a slope that faces the
-- arena's middle neither half of its width may sink into the hill.
local function cliffs(x: number, z: number): number
	local along = 6000 * math.atan2(z, x - 16200)
	local out = math.sqrt((x - 16200) ^ 2 + z ^ 2) - 6000
	return 200 * math.clamp((along % 700 - 300) / 20, 0, 1) - 200 * math.clamp((along % 700 - 610) / 20, 0, 1) + out
end
hills = cliffs
camera.CFrame = CFrame.new(16200 + 5900, 100, 0)
attributes.CloseMovesAt = now + 200
attributes.CloseStart = 6000.6
tick()
local seen = 0
for _, part in made do
	local size, frame = part.Size, part.CFrame
	if size.Y < 6 and size.X < 8 and (frame.Position - camera.CFrame.Position).Magnitude < 1200 then
		for _, share in { -0.45, 0, 0.45 } do
			local spot = frame:PointToWorldSpace(Vector3.new(0, -size.Y / 2, size.Z * share))
			local turn, away = math.atan2(spot.Z, spot.X - 16200), math.huge
			for step = -30, 30 do
				local by = turn + step * 0.5 / 6000
				local x, z = 16200 + 6000.6 * math.cos(by), 6000.6 * math.sin(by)
				away = math.min(away, (Vector3.new(x, cliffs(x, z), z) - spot).Magnitude)
			end
			assert(away <= 8, `the line is {away} studs off the ground at a cliff`)
		end
		if math.abs(frame.LookVector.Y) < 0.1 then
			for _, side in { -0.5, 0.5 } do
				local edge = frame:PointToWorldSpace(Vector3.new(size.X * side, size.Y / 2, 0))
				assert(edge.Y > cliffs(edge.X, edge.Z) + 1, "half of the line is inside the hillside")
			end
		end
		seen += 1
	end
end
assert(seen >= 60, `only {seen} pieces of the line are near the camera at the cliffs`)
assert(#made == count, "parts are moved, never made again")

-- Whoever stays in the hangar doesn't get it, and it goes with the circle.
mech.inMatch = false
tick()
assert(folder.Parent == nil)
mech.inMatch = true
tick()
assert(folder.Parent == workspace)
attributes.CloseMiddle = nil
tick()
assert(folder.Parent == nil)

print("ok: the wall stands at the edge, moves with it and nothing can hit it")

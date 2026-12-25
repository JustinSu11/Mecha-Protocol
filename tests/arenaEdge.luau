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
-- How high the ground is at a place, or nothing where there is none.
local groundAt: (number, number) -> number? = function()
	return nil
end
local workspace = {
	CurrentCamera = camera,
	Terrain = {},
	WaitForChild = function()
		return mechs
	end,
	Raycast = function(_, from: any, way: any)
		local height = groundAt(from.X, from.Z)
		if height and height <= from.Y and height >= from.Y + way.Y then
			return { Position = Vector3.new(from.X, height, from.Z) }
		end
		return nil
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

-- The arena has ridges up to 1,480 studs high and a pit 450 deep. The wall stands on the ground wherever it is and rises
-- 600 studs over it, and the line lies on it.
groundAt = function(x, z)
	return if x > 300 then 1480 elseif z > 300 then -450 else 0
end
attributes.CloseMiddle = Vector3.new(0, 0, 0.001)
tick()
local function reaches(x: number, z: number): (number, number, number)
	local low, high, line = math.huge, -math.huge, math.huge
	for _, part in made do
		local size, from = part.Size, part.CFrame:PointToObjectSpace(Vector3.new(x, part.CFrame.Position.Y, z))
		if size.Y >= 330 and size.X > 20 and math.abs(from.X) <= size.X / 2 and math.abs(from.Z) < 5 then
			low = math.min(low, part.CFrame.Position.Y - size.Y / 2)
			high = math.max(high, part.CFrame.Position.Y + size.Y / 2)
		elseif
			size.Y < 10
			and size.Z > 20
			and (part.CFrame.Position * Vector3.new(1, 0, 1) - Vector3.new(x, 0, z)).Magnitude < 40
		then
			line = math.min(line, math.abs(part.CFrame.Position.Y - (groundAt(x, z) :: number)))
		end
	end
	return low, high, line
end
for _, place in { Vector3.new(700, 0, 20), Vector3.new(20, 0, 700), Vector3.new(-700, 0, 20) } do
	local height = groundAt(place.X, place.Z) :: number
	local low, high, line = reaches(place.X, place.Z)
	assert(low < height, `the wall floats: it ends at {low}, the ground is at {height}`)
	assert(high >= height + 600, `the wall is buried: its top is at {high}, the ground at {height}`)
	assert(line < 10, `the line is {line} studs off the ground`)
end
for _, part in made do
	assert(math.max(part.Size.X, part.Size.Y, part.Size.Z) <= 2048, "Roblox makes no part this long")
end
groundAt = function()
	return nil
end
attributes.CloseMiddle = Vector3.zero
tick()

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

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
local workspace = {
	CurrentCamera = camera,
	Terrain = {},
	WaitForChild = function()
		return mechs
	end,
	Raycast = function()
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
			assert(part.Transparency > 0.3 and part.Transparency < 0.8, "the wall is see-through")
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

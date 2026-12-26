--!strict
-- The break is only 10 seconds long when every squad is ready. Building the new arena takes more than half of it, and the
-- launch waits until the server has found places for the lifts. So the real search has to be done in the seconds that are
-- left, without holding up the server's frames.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- Measured in Studio on the Solo arena on 2026-12-24: 3.07 seconds of work for 16,665 rays, and 5.5 seconds to build the
-- arena.
local RAY = 3.07 / 16665
-- From docs/DESIGN.md: lifts of 360 studs, 32 marked places that are level, and 8,002 studs from the middle to the edge.
local HALF = Vector3.new(180, 228, 180)
local APOTHEM = 8002
local SQUADS = 32
local FRAME = 1 / 60
local LEFT = 10 - 5.5

local now, rays = 0, 0
-- When the frame started, and the longest time the search held one up.
local frameAt, longest = 0, 0
-- Rolling ground, with a level place here and there.
local function heightAt(x: number, z: number): number
	if x % 1100 < 440 and z % 1100 < 440 then
		return 0
	end
	return 12 * math.sin(x / 90) * math.cos(z / 110) + 4 * math.sin(z / 40)
end

-- The arena stands far from the yard, as all maps but one do.
local MIDDLE = Vector3.new(16200, 0, -9353)
local arena = {
	IsA = function() end,
	GetAttribute = function()
		return MIDDLE
	end,
}
-- The marked places, in the middle of level squares. The farthest is 6,560 studs from the middle.
local pads = {}
local allFace = false
for column = math.floor((MIDDLE.X - 6560) / 1100), math.floor((MIDDLE.X + 6560) / 1100) do
	for row = math.floor((MIDDLE.Z - 6560) / 1100), math.floor((MIDDLE.Z + 6560) / 1100) do
		local at = CFrame.new(column * 1100 + 220, 0, row * 1100 + 220)
		if #pads < SQUADS and (column + row) % 3 == 0 and (at.Position - MIDDLE).Magnitude <= 6560 then
			-- Every second one says itself which way its lift faces.
			local faces = #pads % 2 == 1
			table.insert(pads, {
				CFrame = if faces then at * CFrame.Angles(0, math.rad(8 + 90 * (#pads // 2)), 0) else at,
				GetAttribute = function()
					return if faces or allFace then true else nil
				end,
				IsA = function()
					return true
				end,
				IsDescendantOf = function()
					return true
				end,
			})
		end
	end
end
local yard = {
	GetAttribute = function()
		return APOTHEM
	end,
	FindFirstChild = function()
		return arena
	end,
	GetPivot = function()
		return CFrame.new()
	end,
}
local services: any = {
	CollectionService = {
		GetTagged = function()
			return pads
		end,
	},
	RunService = {
		Heartbeat = {
			Wait = function()
				longest = math.max(longest, now - frameAt)
				-- The next frame starts on time, unless the work took longer than this one.
				now = math.max(now, frameAt + FRAME)
				frameAt = now
			end,
		},
	},
}
local Arenas = luau.load(fs.readFile("src/shared/Arenas.luau"), { debugName = "Arenas" })()
services.ReplicatedStorage = { Shared = { Arenas = Arenas } }
local environment = {
	require = function(module: any)
		return module
	end,
	Vector3 = Vector3,
	CFrame = CFrame,
	Enum = { RaycastFilterType = { Include = 1 } },
	RaycastParams = {
		new = function()
			return {}
		end,
	},
	OverlapParams = {
		new = function()
			return {}
		end,
	},
	Random = {
		new = function()
			return {
				NextNumber = function(_, low: number, high: number): number
					return low + (high - low) * math.random()
				end,
			}
		end,
	},
	os = {
		clock = function()
			return now
		end,
	},
	game = {
		GetService = function(_, name: string)
			return (services :: any)[name]
		end,
	},
	workspace = {
		Terrain = {},
		Raycast = function(_, from: any)
			now += RAY
			rays += 1
			return { Position = Vector3.new(from.X, heightAt(from.X, from.Z), from.Z) }
		end,
		GetPartBoundsInBox = function()
			return {}
		end,
	},
}
local LiftSites = luau.load(fs.readFile("src/server/LiftSites.luau"), { environment = environment :: any })()

math.randomseed(1)
local sites = LiftSites.find(yard, HALF, SQUADS)
assert(#sites >= SQUADS, `Only {#sites} places for the lifts of {SQUADS} squads`)
-- All of them in the arena, well inside its wall.
for _, site in sites do
	local offset = site.Position - MIDDLE
	assert(Vector3.new(offset.X, 0, offset.Z).Magnitude <= APOTHEM - 580, `A lift comes up {offset} from the middle`)
end
-- The first thing a player sees of a match is what is in front of the lift.
for index, pad in pads do
	local site
	for _, item in sites do
		if (item.Position - pad.CFrame.Position).Magnitude < 1 then
			site = item
		end
	end
	assert(site, `There is no lift on marked place {index}`)
	if pad.GetAttribute() then
		assert(
			site.LookVector:Dot(pad.CFrame.LookVector) > 0.999,
			`The lift on place {index} doesn't face the way it says`
		)
	else
		local toMiddle = (MIDDLE - site.Position).Unit
		assert(site.LookVector:Dot(toMiddle) > 0.7, `The lift on place {index} doesn't face the middle`)
	end
end
-- Without as much work as in the real arena, the time below says nothing.
assert(rays >= 16000, `Only {rays} rays, so this ground is easier to search than the real one`)
assert(now <= LEFT, string.format("The search takes %.1f seconds, so ready squads wait for it", now))
assert(longest < FRAME, string.format("The search holds up a frame for %.1f ms", longest * 1000))

-- An arena that says which way every lift faces has a view, a road and a frame for each. No lift comes up beside them.
allFace = true
local prepared = LiftSites.find(yard, HALF, SQUADS)
assert(#prepared == SQUADS, `{#prepared} places on an arena that prepared {SQUADS}`)
for _, site in prepared do
	local isMarked = false
	for _, pad in pads do
		isMarked = isMarked or (site.Position - pad.CFrame.Position).Magnitude < 1
	end
	assert(isMarked, "A lift comes up beside the places that the arena prepared")
end
print(
	"ok: places for the lifts are found within the shortest break, and only on the prepared ones where there are enough"
)

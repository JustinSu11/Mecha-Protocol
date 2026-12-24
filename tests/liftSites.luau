--!strict
-- The break is only 10 seconds long when every squad is ready. Building the new arena takes more than half of it, and the
-- launch waits until the server has found places for the lifts. So the real search has to be done in the seconds that are
-- left, without holding up the server's frames.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- Measured in Studio on the Solo arena on 2026-12-24: 3.07 seconds of work for 16,665 rays, half the size of a lift, and
-- 5.5 seconds to build the arena.
local RAY = 3.07 / 16665
local HALF = Vector3.new(87.5, 228, 87.5)
local APOTHEM = 3200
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

local arena = { IsA = function() end }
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
local services = {
	CollectionService = {
		GetTagged = function()
			return {}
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
local environment = {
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
local sites = LiftSites.find(yard, HALF)
assert(#sites >= 32, `Only {#sites} places for the lifts of 32 squads`)
-- Without as much work as in the real arena, the time below says nothing.
assert(rays >= 16000, `Only {rays} rays, so this ground is easier to search than the real one`)
assert(now <= LEFT, string.format("The search takes %.1f seconds, so ready squads wait for it", now))
assert(longest < FRAME, string.format("The search holds up a frame for %.1f ms", longest * 1000))
print("ok: places for the lifts are found within the shortest break")

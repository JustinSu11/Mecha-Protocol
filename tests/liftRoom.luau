-- Looks for places for a lift with the real code, on flat ground under a bridge.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- How high the bridge over the whole arena is, in studs.
local bridge = 0
local function thing(attributes: { [string]: any })
	return {
		GetAttribute = function(_, name)
			return attributes[name]
		end,
		FindFirstChild = function()
			return {}
		end,
		GetPivot = function()
			return CFrame.new()
		end,
	}
end
local function anything()
	return {}
end
local LiftSites = luau.load(fs.readFile("src/server/LiftSites.luau"), {
	environment = {
		require = function()
			return {
				frame = function()
					return CFrame.new()
				end,
			}
		end,
		game = {
			GetService = function()
				return { GetTagged = anything, Shared = {} }
			end,
		},
		workspace = {
			Raycast = function(_, from)
				return { Position = Vector3.new(from.X, 0, from.Z) }
			end,
			GetPartBoundsInBox = function(_, frame, size)
				local isUnder = frame.Position.Y + size.Y / 2 < bridge and frame.Position.Y - size.Y / 2 > 0
				return if isUnder
					then {}
					else { {
						IsA = function()
							return false
						end,
					} }
			end,
		},
		RaycastParams = { new = anything },
		OverlapParams = { new = anything },
		Random = {
			new = function()
				return {
					NextNumber = function(_, low, high)
						return (low + high) / 2
					end,
				}
			end,
		},
		os = {
			clock = function()
				return 0
			end,
		},
		CFrame = CFrame,
		Vector3 = Vector3,
		Enum = roblox.Enum,
		typeof = roblox.typeof or typeof,
	},
})()

local function sites(wide: number, height: number): number
	bridge = height
	return #LiftSites.find(thing({ ArenaApothem = 1500 }), Vector3.new(wide / 2, 0, wide / 2), 1)
end
-- A mech of 120 studs comes up on a lift 136 wide, and one of 330 studs on a lift 360 wide (docs/maps/giant-bay.md).
assert(sites(136, 200) > 0, "A small lift doesn't come up under a bridge at 200")
assert(sites(136, 120) == 0, "A mech of 120 studs comes up into a bridge at 120")
assert(sites(360, 330) == 0, "A mech of 330 studs comes up into a bridge at 330")
assert(sites(360, 400) > 0, "A big lift doesn't come up under a bridge at 400")

print("ok: lifts come up where the tallest mech they carry fits")

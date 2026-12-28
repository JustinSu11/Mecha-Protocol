-- Changing the wrecks between two matches must not copy the arena's ground when no wreck changes it (docs/DESIGN.md, "The
-- arena"). The new arena has ten sites on 16,000 studs of ground, and its wrecks are models without banks.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local copies, pastes = 0, 0
local terrain = {
	CopyRegion = function()
		copies += 1
		return {}
	end,
	PasteRegion = function()
		pastes += 1
	end,
}
local function load(): any
	return luau.load(fs.readFile("src/server/ArenaGround.luau"), {
		injectGlobals = true,
		environment = {
			game = {
				GetService = function(_, name: string)
					return if name == "RunService"
						then { Heartbeat = { Wait = function() end } }
						else { Shared = { Arenas = "Arenas" } }
				end,
			},
			workspace = { Terrain = terrain },
			script = { Parent = { ArenaPlan = "ArenaPlan" } },
			require = function()
				return {
					frame = function()
						return roblox.CFrame.new(16200, 1, 0)
					end,
				}
			end,
			Vector3 = roblox.Vector3,
			Vector3int16 = roblox.Vector3int16,
			Region3int16 = roblox.Region3int16,
			Enum = roblox.Enum,
		},
	})()
end

local kit = roblox.Instance.new("Folder")
for _, name in { "Town", "Quarry" } do
	local module = roblox.Instance.new("Model")
	module.Name = name
	module.Parent = kit
end
local yard: any = {
	GetPivot = function()
		return roblox.CFrame.new(16200, 1, 0)
	end,
}
local places = { { x = -2800, z = 0, y = 374 }, { x = 2000, z = -5100, y = -450 } }
local ground = load()
for _ = 1, 3 do
	ground.restore(yard, places, 800, kit)
end
assert(copies == 0 and pastes == 0, `{copies} copies and {pastes} pastes for wrecks that don't touch the ground`)

-- A module with banks still finds the ground as the map has it, in every match after the first.
local banks = roblox.Instance.new("Folder")
banks.Name = "ScrapBanks"
banks.Parent = kit:GetChildren()[1]
ground = load()
ground.restore(yard, places, 800, kit)
assert(copies == 2 and pastes == 0, "the ground is kept once, before a module changes it")
ground.restore(yard, places, 800, kit)
assert(copies == 2 and pastes == 2, "and put back before the next modules come")

print("ok: only wrecks with banks make the server keep the ground")

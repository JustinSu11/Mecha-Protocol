--!strict
-- A module's banks turn into terrain, and the ground is as it was once the next modules come, in whatever arena.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- The terrain is the set of places that were filled.
local filled: { [any]: boolean } = {}
local function inside(at: any, region: any): boolean
	local low, high = region.Min * 4, (region.Max + roblox.Vector3int16.new(1, 1, 1)) * 4
	return at.X >= low.X and at.X < high.X and at.Y >= low.Y and at.Y < high.Y and at.Z >= low.Z and at.Z < high.Z
end
local function cells(corner: any, size: any): any
	return { Min = corner, Max = corner + size }
end
local Terrain = {
	CopyRegion = function(_, region: any)
		local held: { any } = {}
		for at in filled do
			if inside(at, region) then
				table.insert(held, at)
			end
		end
		return { held = held, size = region.Max - region.Min }
	end,
	PasteRegion = function(_, copy: any, corner: any)
		for at in table.clone(filled) do
			if inside(at, cells(corner, copy.size)) then
				filled[at] = nil
			end
		end
		for _, at in copy.held do
			filled[at] = true
		end
	end,
	FillWedge = function(_, frame: any)
		filled[frame.Position] = true
	end,
}
local Ground = luau.load(fs.readFile("src/server/ArenaGround.luau"), {
	environment = {
		workspace = { Terrain = Terrain },
		game = {
			GetService = function()
				return { Heartbeat = { Wait = function() end } }
			end,
		},
		Region3int16 = {
			new = function(low: any, high: any)
				return { Min = low, Max = high }
			end,
		},
		Vector3int16 = roblox.Vector3int16,
		Vector3 = Vector3,
		Enum = roblox.Enum,
	} :: any,
})()

local function module(x: number): any
	local slot = roblox.Instance.new("Model") :: any
	local banks = roblox.Instance.new("Folder") :: any
	banks.Name = "ScrapBanks"
	banks.Parent = slot
	local wedge = roblox.Instance.new("WedgePart") :: any
	wedge.CFrame = CFrame.new(x, 10, 0)
	wedge.Size = Vector3.new(40, 20, 40)
	wedge.Position = Vector3.new(x, 10, 0)
	wedge.Parent = banks
	return slot
end

local function count(): number
	local total = 0
	for _ in filled do
		total += 1
	end
	return total
end

-- The ground the map has itself stays.
local own = Vector3.new(2, 2, 2)
filled[own] = true
-- Neighbors whose regions overlap, in an arena far away, and the same arena twice.
for _ = 1, 2 do
	for _, x in { 0, 30, 16200 } do
		Ground.raise(module(x))
	end
	assert(count() == 4)
	Ground.restore()
	assert(count() == 1 and filled[own], `{count() - 1} banks are left in the ground`)
end
-- A module without banks is left alone.
Ground.raise(roblox.Instance.new("Model") :: any)
Ground.restore()
assert(count() == 1)

print("ok: the ground of a module's banks goes back to how the map has it")

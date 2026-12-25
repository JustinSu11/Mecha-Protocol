--!strict
-- The arena's ground is smooth terrain. A module's banks are wedges, so it would show plain parts on smooth ground. When a
-- module comes into the arena, its banks turn into terrain and the wedges disappear. Before the next modules come, the
-- ground of every slot goes back to how the map has it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Arenas = require(ReplicatedStorage.Shared.Arenas)

local ArenaPlan = require(script.Parent.ArenaPlan)

local Ground = {}

-- Terrain is made of cells this many studs wide.
local CELL = 4
-- How far below and above its middle a slot's banks can reach.
local BELOW, ABOVE = 80, 660

type Saved = { corner: Vector3int16, copy: TerrainRegion }
local saved: { Saved }? = nil

local function cell(v: number): number
	return math.floor(v / CELL)
end

-- Keeps the ground of every slot the first time, while no module has changed it yet. Without banks in any of the kit's
-- `modules` nothing changes the ground, and copying it would be 7 million cells for each slot.
function Ground.restore(yard: Model, places: { ArenaPlan.Place }, slotSize: number, modules: Instance)
	local hasBanks = false
	for _, module in modules:GetChildren() do
		hasBanks = hasBanks or module:FindFirstChild("ScrapBanks") ~= nil
	end
	if not hasBanks then
		return
	end
	local terrain = workspace.Terrain
	if not saved then
		local list: { Saved } = {}
		local half = slotSize / 2 + CELL
		for _, place in places do
			local middle = Arenas.frame(yard) * Vector3.new(place.x, place.y or 0, place.z)
			local low = Vector3int16.new(cell(middle.X - half), cell(middle.Y - BELOW), cell(middle.Z - half))
			local high = Vector3int16.new(cell(middle.X + half), cell(middle.Y + ABOVE), cell(middle.Z + half))
			table.insert(list, { corner = low, copy = terrain:CopyRegion(Region3int16.new(low, high)) })
			RunService.Heartbeat:Wait()
		end
		saved = list
		return
	end
	for _, item in saved do
		terrain:PasteRegion(item.copy, item.corner, true)
		RunService.Heartbeat:Wait()
	end
end

local KINDS: { [Enum.Material]: Enum.Material } = {
	[Enum.Material.Rock] = Enum.Material.Rock,
	[Enum.Material.Slate] = Enum.Material.Slate,
}

-- Turns the banks of a module that stands in the arena into terrain.
function Ground.raise(slot: Model)
	local banks = slot:FindFirstChild("ScrapBanks")
	if not banks then
		return
	end
	local terrain = workspace.Terrain
	for _, wedge in banks:GetDescendants() do
		if wedge:IsA("WedgePart") then
			terrain:FillWedge(wedge.CFrame, wedge.Size, KINDS[wedge.Material] or Enum.Material.Ground)
			wedge.Transparency = 1
			wedge.CanCollide = false
			wedge.CanQuery = false
			wedge.CanTouch = false
			wedge.CastShadow = false
		end
	end
end

return Ground

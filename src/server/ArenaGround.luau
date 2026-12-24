--!strict
-- The arena's ground is smooth terrain. A module's banks are wedges, so it would show plain parts on smooth ground. When a
-- module comes into the arena, its banks turn into terrain and the wedges disappear. Before the next modules come, the
-- ground goes back to how it was, wherever in the world that arena is.
local RunService = game:GetService("RunService")

local Ground = {}

-- Terrain is made of cells this many studs wide.
local CELL = 4

type Saved = { corner: Vector3int16, copy: TerrainRegion }
-- The ground under each module's banks as it was before them, in the order they turned into terrain.
local saved: { Saved } = {}

-- Puts back the ground of every module that was raised. Newest first, because the regions of neighbors can overlap.
function Ground.restore()
	local terrain = workspace.Terrain
	while #saved > 0 do
		local item = table.remove(saved) :: Saved
		terrain:PasteRegion(item.copy, item.corner, true)
		RunService.Heartbeat:Wait()
	end
end

local KINDS: { [Enum.Material]: Enum.Material } = {
	[Enum.Material.Rock] = Enum.Material.Rock,
	[Enum.Material.Slate] = Enum.Material.Slate,
}

-- The cells that hold all of `wedges`, of which there is at least one.
local function around(wedges: { WedgePart }): Region3int16
	local low, high = wedges[1].Position, wedges[1].Position
	for _, wedge in wedges do
		local frame, size = wedge.CFrame, wedge.Size / 2
		local half = (frame.XVector * size.X):Abs() + (frame.YVector * size.Y):Abs() + (frame.ZVector * size.Z):Abs()
		low = low:Min(frame.Position - half)
		high = high:Max(frame.Position + half)
	end
	local function cell(v: number): number
		return math.floor(v / CELL)
	end
	return Region3int16.new(
		Vector3int16.new(cell(low.X) - 1, cell(low.Y) - 1, cell(low.Z) - 1),
		Vector3int16.new(cell(high.X) + 1, cell(high.Y) + 1, cell(high.Z) + 1)
	)
end

-- Turns the banks of a module that stands in the arena into terrain.
function Ground.raise(slot: Model)
	local banks = slot:FindFirstChild("ScrapBanks")
	if not banks then
		return
	end
	local wedges: { WedgePart } = {}
	for _, item in banks:GetDescendants() do
		if item:IsA("WedgePart") then
			table.insert(wedges, item)
		end
	end
	if #wedges == 0 then
		return
	end
	local terrain = workspace.Terrain
	local region = around(wedges)
	table.insert(saved, { corner = region.Min, copy = terrain:CopyRegion(region) })
	for _, wedge in wedges do
		terrain:FillWedge(wedge.CFrame, wedge.Size, KINDS[wedge.Material] or Enum.Material.Ground)
		wedge.Transparency = 1
		wedge.CanCollide = false
		wedge.CanQuery = false
		wedge.CanTouch = false
		wedge.CastShadow = false
	end
end

return Ground

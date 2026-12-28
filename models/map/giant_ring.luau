--!nocheck
-- Builds the whole hangar of docs/maps/giant-bay.md: all 32 bays with their docks in one ring, the yard in the middle and the plain
-- ground behind the ring.
--
-- Run it in Studio: `require(giant_ring)(workspace.SoloYard, tools)`. `tools` has the other scripts of this folder and what they
-- need: `bay` is giant_bay.luau, `yard` is giant_yard.luau, `dock` is dock.luau, `station` is station.luau, and `meshes`, `ids` and
-- `plan` are what dock.luau wants. `dress`, if there is one, gets (yard, slot) once each bay stands, for the modeled pieces in front of
-- the plain ones, and `dressYard` gets (yard) once the yard does.
-- Running it again replaces only what it made.

local Plan = require(script.Parent.giant_plan)

local V = Vector3.new
-- The arena thread names the final color once its ground is judged in Studio.
local GROUND = Color3.fromHex("#7C7468")

-- Flat ground from the ring to behind the foundry, seen by a mech that flies and past a mech so tall that its pilot loses the roof.
-- Nobody gets out here. The arenas and their own ground start where it ends.
local function groundBehind(yard, ring)
	local old = ring:FindFirstChild("OuterGround")
	if old then
		old:Destroy()
	end
	local ground = Instance.new("Model")
	ground.Name = "OuterGround"
	-- Every device keeps it, or the foundry floats for a player on the far side of the yard.
	ground.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	local middle = Plan.middle(yard)
	-- It starts under the hall, so there is no gap behind the wall. Two neighbors overlap, so they lie at different heights.
	local AROUND, START = 40, Plan.WALL - 20
	for index = 1, AROUND do
		local part = Instance.new("Part")
		part.Name = "Ground"
		part.Anchored = true
		part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		part.Size = V(2 * Plan.FAR * math.tan(math.pi / AROUND), 4, Plan.FAR - START)
		part.CFrame = middle
			* CFrame.Angles(0, math.rad(360 / AROUND * index), 0)
			* CFrame.new(0, if index % 2 == 0 then -8 else -11, (START + Plan.FAR) / 2)
		part.Color, part.Material = GROUND, Enum.Material.Ground
		part.CastShadow, part.CanTouch = false, false
		part.Parent = ground
	end
	ground.Parent = ring
	return `Outer ground: {#ground:GetChildren()} parts`
end

return function(yard, tools)
	local ring = yard.HangarRing
	local said = {}
	for slot = 1, Plan.BAYS do
		local dock = ring.Docks[string.format("Dock%02d", slot)]
		table.insert(said, tools.bay(yard, slot))
		table.insert(said, tools.dock(dock, tools.meshes, tools.ids, tools.plan))
		-- dock.luau makes the rig and the desk as big as they were drawn.
		dock:SetAttribute("PilotSized", nil)
		tools.station(dock)
		if tools.dress then
			tools.dress(yard, slot)
		end
	end
	table.insert(said, tools.yard(yard))
	if tools.dressYard then
		table.insert(said, tools.dressYard(yard))
	end
	table.insert(said, groundBehind(yard, ring))
	return table.concat(said, "\n")
end

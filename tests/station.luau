--!nocheck
-- The pilot rig and the builder's desk have to fit a pilot, who is about 5 studs tall (docs/DESIGN.md, Scale). Runs
-- models/map/station.luau on the dock that dock.luau builds, and on an older dock as docs/maps/dock01.json describes it.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local DockPlan = require("../src/shared/DockPlan")
local CFrame, Vector3, Instance = roblox.CFrame, roblox.Vector3, roblox.Instance

local PILOT, SOLES = 5, 3

local services = {}
for _, name in { "ReplicatedStorage", "ServerStorage" } do
	services[name] = Instance.new("Folder")
	services[name].Name = name
end
local function add(class: string, name: string, parent)
	local made = Instance.new(class)
	made.Name = name
	made.Parent = parent
	return made
end
add("Folder", "PartModels", services.ReplicatedStorage)
services.AssetService = {
	CreateMeshPartAsync = function()
		return Instance.new("MeshPart")
	end,
}
local environment = {
	game = {
		GetService = function(_, name: string)
			return services[name]
		end,
	},
	Instance = Instance,
	CFrame = CFrame,
	Vector3 = Vector3,
	Color3 = roblox.Color3,
	Enum = roblox.Enum,
	UDim2 = roblox.UDim2,
	Font = roblox.Font,
	Content = {
		fromAssetId = function(id)
			return id
		end,
	},
}
local function run(path: string)
	return luau.load(fs.readFile(path), { debugName = path, environment = environment })()
end
local station = run("models/map/station.luau")

-- Somewhere on the ring, turned, so a mistake in the axes shows.
local SPOT = CFrame.new(900, 12, -2100) * CFrame.Angles(0, 0.7, 0)
local FLOOR = -0.2

-- The lowest and highest corner of a part, seen from the dock.
local function box(part): (Vector3, Vector3)
	local place, half = SPOT:ToObjectSpace(part.CFrame), part.Size / 2
	local x, y, z = place.RightVector * half.X, place.UpVector * half.Y, place.LookVector * half.Z
	local reach = Vector3.new(
		math.abs(x.X) + math.abs(y.X) + math.abs(z.X),
		math.abs(x.Y) + math.abs(y.Y) + math.abs(z.Y),
		math.abs(x.Z) + math.abs(y.Z) + math.abs(z.Z)
	)
	return place.Position - reach, place.Position + reach
end
local function heights(part): (number, number)
	local low, high = box(part)
	return low.Y - FLOOR, high.Y - FLOOR
end
local function near(a: number, b: number, by: number): boolean
	return math.abs(a - b) <= by
end
local function flat(a: Vector3, b: Vector3): number
	return ((a - b) * Vector3.new(1, 0, 1)).Magnitude
end

-- With a pilot plugged in, the harness cables end over the shoulders, whose top is 0.8 above and whose outside is 2 beside
-- the middle of the body, and clear of the head, which is 0.6 to each side. DockMotion swings each one around its upper end,
-- 0.35 studs towards the chest.
local function harness(dock)
	local pilot, count = SPOT:PointToObjectSpace(dock.Rig.CFrame.Position), 0
	for _, part in dock.PilotRig:GetChildren() do
		if part.Name == "Umbilical" then
			local place = SPOT:ToObjectSpace(part.CFrame)
			local along = place.RightVector * part.Size.X / 2
			local down = if along.Y < 0 then along else -along
			local top, reach = place.Position - down, down * 2
			local toward = pilot + Vector3.new(0, 1, 0) - (top + reach)
			local swing = CFrame.fromAxisAngle(reach:Cross(toward).Unit, 0.35 / reach.Magnitude)
			local tip = top + swing * reach - pilot
			assert(tip.Y > 0.8 and tip.Y < 1.3, `a harness cable ends {tip.Y} studs above the pilot's middle`)
			local beside = (tip * Vector3.new(1, 0, 1)).Magnitude
			assert(beside > 0.9 and beside < 1.7, `a harness cable ends {beside} studs beside the pilot`)
			count += 1
		end
	end
	assert(count == 2, "the rig lost a harness cable")
end

-- The dock of dock.luau.
do
	local dock = add("Model", "Dock01")
	for _, name in { "MechSpot", "Rig", "PilotSpawn" } do
		add("Part", name, dock).CFrame = SPOT
	end
	local rig = add("Folder", "PilotRig", dock)
	for _, name in { "Umbilical", "Umbilical", "Emitter", "PlugIn" } do
		add("Part", name, rig)
	end
	local controls = add("Folder", "BuilderControls", dock)
	add("Part", "BuildHere", controls).Size = Vector3.new(1, 1, 1)
	local meshes, ids = run("models/map/dock_meshes.luau"), {}
	for name, channels in meshes do
		for channel in channels do
			ids[`{name}.{channel}`] = 1
		end
	end
	run("models/map/dock.luau")(dock, meshes, ids, DockPlan)
	station(dock)

	local arms, desk = {}, nil
	for _, part in dock.Solids:GetChildren() do
		if part.Name == "Arm" then
			table.insert(arms, part)
		elseif part.Name == "Desk" then
			desk = part
		end
	end
	assert(#arms == 2, "the rig lost an arm")
	local marker = dock.Rig.CFrame.Position
	for _, arm in arms do
		local _, top = heights(arm)
		assert(top < PILOT * 1.7, `an arm of the rig is {top} studs high`)
		-- Close enough to look like a harness, with room for wide shoulders.
		local beside = flat(arm.CFrame.Position, marker) - 2.4 / 2
		assert(beside > 2 and beside < 4, `an arm stands {beside} studs beside the pilot`)
	end
	local base = dock.Solids["Rig base"]
	local low, high = heights(base)
	assert(near(low, 0, 0.01) and base.CanCollide, "the base of the rig doesn't stand on the floor")
	assert(high > 0.3 and high < 1, `the base of the rig is {high} studs high`)
	local soles = SPOT:PointToObjectSpace(marker).Y - FLOOR - SOLES
	assert(near(soles, high, 0.01), "the pilot sinks into the base of the rig")
	assert(rig.PlugIn.CFrame == dock.Rig.CFrame, "the plug left the pilot")

	harness(dock)

	local _, top = heights(desk)
	assert(top < PILOT * 0.85, `the desk is {top} studs high`)
	local here = controls.BuildHere.CFrame.Position
	assert(near(SPOT:PointToObjectSpace(here).Y - FLOOR, SOLES, 0.01), "the desk's prompt isn't at the pilot's height")
	local apart = flat(here, marker)
	assert(apart > 6 and apart < 20, `the desk's prompt is {apart} studs from the rig`)
	assert(flat(here, desk.CFrame.Position) > 6 * 0.65 / 2, "the desk's prompt is inside the desk")

	-- A second run changes nothing.
	local before = {}
	for _, part in dock:GetDescendants() do
		if part:IsA("BasePart") then
			before[part] = { part.Size, part.CFrame }
		end
	end
	station(dock)
	for _, part in dock:GetDescendants() do
		if part:IsA("BasePart") then
			local was = before[part]
			assert(was and was[1] == part.Size and was[2] == part.CFrame, `a second run moved {part.Name}`)
		end
	end
end

-- One of the older docks.
do
	local dock = add("Model", "Dock02")
	local rig, controls = add("Folder", "PilotRig", dock), add("Folder", "BuilderControls", dock)
	for _, item in serde.decode("json", fs.readFile("docs/maps/dock01.json")).dock.parts do
		local folder, name = string.match(item.path, "^Docks%.Dock01%.(%a+)%.([^%.]+)$")
		local parent = if folder == "PilotRig" then rig elseif folder == "BuilderControls" then controls else nil
		if not parent then
			name = string.match(item.path, "^Docks%.Dock01%.([^%.]+)$")
			parent = if name == "Rig" or name == "MechSpot" then dock else nil
		end
		if parent then
			local part = add(item.class, name, parent)
			part.Size = Vector3.new(table.unpack(item.size))
			part.CFrame = SPOT * CFrame.new(table.unpack(item.cf))
		end
	end
	local far = flat(dock.Rig.CFrame.Position, controls.BuildHere.CFrame.Position)
	-- The power cable that clutter.luau lays from the middle of the rig to the wall, in lengths that overlap a little. In some
	-- docks the first one is short.
	local from = SPOT:PointToObjectSpace(dock.Rig.CFrame.Position) * Vector3.new(1, 0, 1)
	local cables = {}
	for _, first in { 20, 5.4, 4, 2.8 } do
		local lengths = {}
		for _, span in { { 0, first }, { first, first + 20 }, { first + 20, first + 40 } } do
			local cable = Instance.new("MeshPart")
			cable.Material = roblox.Enum.Material.Rubber
			cable.Size = Vector3.new(span[2] - span[1] + 1.5, 2.2, 2.2)
			cable.CFrame = SPOT * CFrame.new(from + Vector3.new((span[1] + span[2]) / 2, 0.9, 0))
			table.insert(lengths, cable)
		end
		cables[first] = lengths
	end
	local clutter = add("Model", "Clutter", dock)
	for _, lengths in cables do
		for _, cable in lengths do
			cable.Parent = clutter
		end
	end
	station(dock)
	for first, lengths in cables do
		local spans = {}
		for _, cable in lengths do
			if cable.Parent then
				local middle = flat(cable.CFrame.Position, dock.Rig.CFrame.Position)
				table.insert(spans, { middle - cable.Size.X / 2, middle + cable.Size.X / 2 })
			end
		end
		assert(spans[1][1] > 4 and spans[1][1] < 7, `the cable on the floor ends {spans[1][1]} studs from the pilot`)
		for i = 2, #spans do
			assert(spans[i][1] <= spans[i - 1][2], `a gap in the cable whose first length is {first}`)
		end
		assert(near(spans[#spans][2], first + 40.75, 0.01), "the far end of the cable moved")
	end

	local beam = rig.Gantry
	local low, high = heights(beam)
	assert(low > PILOT * 1.2 and high < PILOT * 1.8, `the beam of the rig hangs from {low} to {high} studs`)
	local a, b
	for _, part in rig:GetChildren() do
		if part.Name == "Armature" then
			a, b = part, a
		end
	end
	local between = flat(a.CFrame.Position, b.CFrame.Position) - 2 * 0.72
	assert(between > 5 and between < 7, `{between} studs between the arms of the rig`)
	harness(dock)
	low, high = heights(controls.Keyboard)
	assert(low > PILOT * 0.4 and high < PILOT * 0.7, `the keyboard is {high} studs high`)
	low, high = heights(controls["Control ID"])
	assert(high < PILOT * 2, `the sign over the desk is {high} studs high`)
	-- The pilot stands on the round plate that players see, and something solid carries them there.
	local soles = SPOT:PointToObjectSpace(dock.Rig.CFrame.Position).Y - FLOOR - SOLES
	local _, plate = heights(rig.Footplate)
	assert(plate > 0.1 and near(soles, plate, 0.01), `the pilot stands at {soles} and the plate ends at {plate} studs`)
	low, high = heights(rig["Rig base"])
	assert(rig["Rig base"].CanCollide and rig["Rig base"].Transparency == 1, "nothing solid in the plate of the rig")
	assert(near(low, 0, 0.01) and near(high, plate, 0.01), `the plate is solid from {low} to {high} studs`)
	assert(
		flat(rig["Rig base"].CFrame.Position, dock.Rig.CFrame.Position) < 0.01,
		"the solid base isn't under the pilot"
	)
	assert(rig.PlugIn.CFrame == dock.Rig.CFrame, "the plug left the pilot")
	assert(
		flat(dock.Rig.CFrame.Position, controls.BuildHere.CFrame.Position) < far,
		"the desk didn't move closer to the rig"
	)
end
print("station: ok")

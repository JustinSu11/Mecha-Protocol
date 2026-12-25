--!nocheck
-- Puts the new hangar and its yard into the game's place, where the old hangar ring stands. make.luau packs it with the scripts of
-- models/map and the asset IDs. It uploads nothing and never saves. Set the attribute MechaHangar of Workspace, in Edit:
-- "build"  checks the place first and changes nothing if something is off, then keeps a copy of the old hangar in
--          ServerStorage.HangarBefore, builds everything and checks it
-- "check"  only checks what stands there
-- "undo"   puts the old hangar back from that copy. Only the ground that got cleared doesn't come back
-- "done"   deletes the copy and what was taken out of the old hangar
-- Every run ends with a line HANGAR OK or HANGAR WRONG.
local AssetService = game:GetService("AssetService")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local PLACE = 0
-- The two scenes must not reach into each other: the hangar ends 5,900 studs from its middle, the arena 8,002 from its own.
local APART = 14000
-- The docks of the old ring stood this far from its middle, and eight of them this far to the side of their bay.
local OLD_DOCK, ASIDE = 3656, -210
-- The attributes of SoloYard that the scripts set.
local ATTRIBUTES = { "GiantOutside", "HangarMiddle", "LiftDepth" }
local HERE = script.Parent

if RunService:IsRunning() then
	return
end

local function tool(name)
	return require(HERE[name])
end
local Plan, ids, meshes = tool("giant_plan"), tool("ids"), tool("dock_meshes")
local V = Vector3.new

-- What the scripts change: the name of each, and where it is.
local function changed()
	local yard = Workspace.SoloYard
	return {
		HangarRing = yard,
		Perimeter = yard,
		["Distant foundry"] = yard,
		Elevator = yard,
		WalkthroughStart = yard.Parent,
	}
end

local function flat(at)
	return V(at.X, 0, at.Z)
end

-- Why the place isn't ready for the build.
local function ready()
	local wrong = {}
	local yard = Workspace:FindFirstChild("SoloYard")
	if not yard then
		return { "there is no SoloYard" }
	end
	for name, parent in changed() do
		if not parent:FindFirstChild(name) then
			table.insert(wrong, `{name} is missing`)
		end
	end
	if #wrong > 0 then
		return wrong
	end
	if yard:GetAttribute("GiantOutside") or ServerStorage:FindFirstChild("HangarBefore") then
		return { "an earlier build is there already, run undo or done first" }
	end
	local ring, middle = yard.HangarRing, Plan.middle(yard).Position
	for _, name in { "Concourse", "PracticeArenas", "TravelStops", "SpectatorSeats" } do
		if not ring:FindFirstChild(name) then
			table.insert(wrong, `HangarRing.{name} is missing`)
		end
	end
	for slot = 1, Plan.BAYS do
		local two = string.format("%02d", slot)
		local dock, lock = ring.Docks:FindFirstChild(`Dock{two}`), ring.Airlocks:FindFirstChild(`Airlock{two}`)
		if not (dock and dock:FindFirstChild("MechSpot") and lock and lock:FindFirstChild("Platform")) then
			table.insert(wrong, `dock or airlock {two} is missing`)
			continue
		end
		local side = if dock:GetAttribute("Aside") then ASIDE else 0
		local off = flat(dock.MechSpot.CFrame.Position)
			- flat((Plan.axes(yard, slot) * CFrame.new(side, 0, OLD_DOCK)).Position)
		if off.Magnitude > 60 then
			table.insert(wrong, `dock {two} is {math.round(off.Magnitude)} studs from where the scripts expect it`)
		end
	end
	local arena = yard.Arena:GetAttribute("Middle")
	if typeof(arena) ~= "Vector3" then
		table.insert(wrong, "the new arena isn't there: SoloYard.Arena has no attribute Middle")
	elseif (flat(arena) - flat(middle)).Magnitude < APART then
		table.insert(wrong, `the new arena is only {math.round((flat(arena) - flat(middle)).Magnitude)} studs away`)
	end
	return wrong
end

-- Every mesh once, so a mesh that doesn't load stops the build before it changes anything.
local function load()
	local missing = {}
	local function try(name)
		for attempt = 1, 5 do
			local ok = pcall(function()
				AssetService:CreateMeshPartAsync(Content.fromAssetId(ids[name]))
			end)
			if ok then
				return
			end
			task.wait(attempt)
		end
		table.insert(missing, `the mesh {name} ({ids[name]}) doesn't load`)
	end
	for name, channels in meshes do
		for channel in channels do
			try(`{name}.{channel}`)
		end
	end
	for _, list in { tool("bay_pieces"), tool("yard_pieces") } do
		for name in list.pieces do
			try(name)
		end
	end
	return missing
end

-- What is wrong with the new hangar.
local function check()
	local yard = Workspace.SoloYard
	local ring, wrong = yard.HangarRing, {}
	local got, want = tool("count")(yard, meshes), tool("want")
	local names = {}
	for name in want do
		table.insert(names, name)
	end
	table.sort(names)
	for _, name in names do
		print(`HANGAR {name}: {got[name]}`)
		if got[name] ~= want[name] then
			table.insert(wrong, `{name}: {got[name]}, expected {want[name]}`)
		end
	end
	local loose, empty = 0, 0
	for _, part in ring:GetDescendants() do
		if part:IsA("BasePart") and not part.Anchored then
			loose += 1
		end
		if part:IsA("MeshPart") and (part.MeshId == "" or part.Size.Magnitude < 0.01) then
			empty += 1
		end
	end
	for name, count in { ["parts aren't anchored"] = loose, ["meshes are empty"] = empty } do
		if count > 0 then
			table.insert(wrong, `{count} {name}`)
		end
	end
	if yard:GetAttribute("HangarMiddle") ~= Plan.middle(yard).Position then
		table.insert(wrong, "HangarMiddle isn't the middle of the yard")
	end
	if (yard:GetAttribute("LiftDepth") or 0) < 352 then
		table.insert(wrong, "LiftDepth is under 352")
	end

	-- Anything else that stands where a mech goes: in the yard, and from there to the wall behind each dock.
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	-- The first spawn stands beside the lane on purpose.
	params.FilterDescendantsInstances = { ring, Workspace.Terrain, yard.Parent.WalkthroughStart }
	params.MaxParts = 200
	local left = {}
	for slot = 1, Plan.BAYS do
		for _, box in { { 700, Plan.DOCK - 320, 1260 }, { 640, 1700, 2900 } } do
			local frame = Plan.axes(yard, slot) * CFrame.new(0, 190, box[2])
			for _, part in Workspace:GetPartBoundsInBox(frame, V(box[1], 370, box[3]), params) do
				local name = string.gsub(part:GetFullName(), "%d+", "#")
				left[name] = (left[name] or 0) + 1
			end
		end
	end
	for name, times in left do
		table.insert(wrong, `stands in the way of mechs: {name}, {times} times`)
	end
	-- The same for ground: rays down from under the roof, along every bay.
	local ground = RaycastParams.new()
	ground.FilterType = Enum.RaycastFilterType.Include
	ground.FilterDescendantsInstances = { Workspace.Terrain }
	local hills = 0
	for slot = 1, Plan.BAYS do
		for out = 100, Plan.WALL - 100, 100 do
			local from = (Plan.axes(yard, slot) * CFrame.new(0, 380, out)).Position
			if Workspace:Raycast(from, V(0, -379, 0), ground) then
				hills += 1
			end
		end
	end
	if hills > 0 then
		table.insert(
			wrong,
			`old ground shows in the hangar at {hills} of {Plan.BAYS * ((Plan.WALL - 100) // 100)} spots`
		)
	end
	return wrong
end

local function build()
	local wrong = ready()
	if #wrong > 0 then
		table.insert(wrong, "nothing was changed")
		return wrong
	end
	print("HANGAR loading every mesh once")
	wrong = load()
	if #wrong > 0 then
		table.insert(wrong, "nothing was changed")
		return wrong
	end

	local dress, dressYard = tool("bay_look")(tool("bay_pieces"), ids), tool("yard_look")(tool("yard_pieces"), ids)

	local yard = Workspace.SoloYard
	local pivot = yard:GetPivot()
	local before = Instance.new("Folder")
	before.Name = "HangarBefore"
	for name, parent in changed() do
		local old = parent[name]
		local copy = old:Clone()
		if not copy or #copy:GetDescendants() ~= #old:GetDescendants() then
			return { `{name} can't be copied whole`, "nothing was changed" }
		end
		copy.Parent = before
	end
	for _, name in ATTRIBUTES do
		before:SetAttribute(name, yard:GetAttribute(name))
	end
	-- An older folder of that name has to survive undo and done.
	local earlier = ServerStorage:FindFirstChild("HangarLeftovers")
	if earlier then
		earlier.Name = "HangarLeftovers earlier"
	end
	before.Parent = ServerStorage
	print(`HANGAR copy of the old one: {#before:GetDescendants()} descendants`)

	local bay = tool("giant_bay")
	tool("giant_ring")(yard, {
		bay = function(...)
			-- Studio stops scripts that never pause.
			task.wait()
			return bay(...)
		end,
		yard = tool("giant_yard"),
		dock = tool("dock"),
		station = tool("station"),
		meshes = meshes,
		ids = ids,
		plan = tool("DockPlan"),
		dress = dress,
		dressYard = dressYard,
	})
	task.wait()
	tool("giant_outside")(yard)
	-- If nobody ever set it, Roblox takes the middle of all parts, and that moved.
	yard.WorldPivot = pivot
	wrong = check()
	if (yard:GetPivot().Position - pivot.Position).Magnitude > 0.1 then
		table.insert(wrong, "the pivot of SoloYard moved")
	end
	return wrong
end

local function undo()
	local before = ServerStorage:FindFirstChild("HangarBefore")
	if not before then
		return { "there is no ServerStorage.HangarBefore" }
	end
	local yard = Workspace.SoloYard
	local pivot = yard:GetPivot()
	for name, parent in changed() do
		local new = parent:FindFirstChild(name)
		if new then
			new:Destroy()
		end
		before[name].Parent = parent
	end
	for _, name in ATTRIBUTES do
		yard:SetAttribute(name, before:GetAttribute(name))
	end
	yard.WorldPivot = pivot
	before:Destroy()
	local leftovers = ServerStorage:FindFirstChild("HangarLeftovers")
	if leftovers then
		leftovers:Destroy()
	end
	local earlier = ServerStorage:FindFirstChild("HangarLeftovers earlier")
	if earlier then
		earlier.Name = "HangarLeftovers"
	end
	print(`HANGAR the old one is back: {#yard.HangarRing:GetDescendants()} descendants in the ring`)
	return {}
end

local function done()
	local wrong = check()
	if not ServerStorage:FindFirstChild("HangarBefore") then
		table.insert(wrong, "there is no ServerStorage.HangarBefore")
	end
	if #wrong > 0 then
		table.insert(wrong, "nothing was deleted")
		return wrong
	end
	for _, name in { "HangarBefore", "HangarLeftovers" } do
		ServerStorage[name]:Destroy()
	end
	local earlier = ServerStorage:FindFirstChild("HangarLeftovers earlier")
	if earlier then
		earlier.Name = "HangarLeftovers"
	end
	return {}
end

local STEPS = { build = build, check = check, undo = undo, done = done }
local busy = false
Workspace:GetAttributeChangedSignal("MechaHangar"):Connect(function()
	local name = Workspace:GetAttribute("MechaHangar")
	-- Plugins load in every window. Only the game's place, or a copy that says it is one, listens.
	if name == nil or not (game.PlaceId == PLACE or Workspace:GetAttribute("MechaHangarCopy")) then
		return
	end
	Workspace:SetAttribute("MechaHangar", nil)
	if busy or not STEPS[name] then
		print(`HANGAR WRONG, {name}: {if busy then "another step still runs" else "no such step"}`)
		return
	end
	busy = true
	local began = os.clock()
	local ok, wrong = xpcall(STEPS[name], function(problem)
		return `{problem}\n{debug.traceback()}`
	end)
	if not ok then
		wrong = { wrong }
	end
	busy = false
	local seconds = math.round(os.clock() - began)
	if #wrong == 0 then
		print(`HANGAR OK, {name}, {seconds} s`)
	else
		print(`HANGAR WRONG, {name}, {seconds} s:\n{table.concat(wrong, "\n")}`)
	end
end)
print("HANGAR plugin is there and waits")

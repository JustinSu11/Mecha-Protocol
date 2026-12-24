-- Swaps the rebuilt guns and legs into this place. Run it in EDIT mode, with WeakSwap.rbxmx in the Plugins folder (it holds asset IDs
-- only and uploads nothing). It stops before it changes anything if the place is not what it expects.
-- 1. moves the old models of these parts out of PartModels into ServerStorage.WeakOld
-- 2. lets the plugin build the new ones (it takes a few minutes: Roblox loads every mesh once)
-- 3. checks every new model, and prints the counts
-- It never saves, and it prints WEAK ok or WEAK WRONG at the end, after up to 15 minutes. undo.luau puts the old models back. done.luau
-- deletes the old ones, after everything is checked.
local NAMES: { string } = { "JunkLauncher", "JunkLauncher2", "JunkLauncher3", "JunkRailgun", "JunkRailgun2", "JunkRailgun3", "JunkScattergun", "JunkScattergun2", "JunkScattergun3", "JunkMortar", "JunkMortar2", "JunkMortar3", "JunkLeg", "JunkLeg2", "JunkLeg3", "JunkQuadLeg", "JunkQuadLeg2", "JunkQuadLeg3", "JunkSpiderLeg", "JunkSpiderLeg2", "JunkSpiderLeg3", "JunkArchSpiderLeg", "JunkArchSpiderLeg2", "JunkArchSpiderLeg3", "SalvageLauncher", "SalvageLauncher2", "SalvageLauncher3", "SalvageRailgun", "SalvageRailgun2", "SalvageRailgun3", "SalvageScattergun", "SalvageScattergun2", "SalvageScattergun3", "SalvageMortar", "SalvageMortar2", "SalvageMortar3", "SalvageLeg", "SalvageLeg2", "SalvageLeg3", "SalvageQuadLeg", "SalvageQuadLeg2", "SalvageQuadLeg3", "SalvageSpiderLeg", "SalvageSpiderLeg2", "SalvageSpiderLeg3", "SalvageArchSpiderLeg", "SalvageArchSpiderLeg2", "SalvageArchSpiderLeg3", "StreetLauncher", "StreetLauncher2", "StreetLauncher3", "StreetRailgun", "StreetRailgun2", "StreetRailgun3", "StreetScattergun", "StreetScattergun2", "StreetScattergun3", "StreetMortar", "StreetMortar2", "StreetMortar3", "StreetLeg", "StreetLeg2", "StreetLeg3", "StreetQuadLeg", "StreetQuadLeg2", "StreetQuadLeg3", "StreetSpiderLeg", "StreetSpiderLeg2", "StreetArchSpiderLeg3", "RiotLauncher", "RiotLauncher2", "RiotLauncher3", "RiotRailgun", "RiotRailgun2", "RiotRailgun3", "RiotScattergun", "RiotScattergun2", "RiotScattergun3", "RiotMortar", "RiotMortar3", "RiotLeg", "RiotLeg2", "RiotLeg3", "RiotQuadLeg", "RiotQuadLeg3", "MilitaryLauncher", "MilitaryRailgun", "MilitaryRailgun3", "MilitaryMortar2", "MilitaryLeg", "MilitaryArchSpiderLeg2", "SiegeLauncher", "SiegeRailgun", "SiegeRailgun3", "SiegeScattergun2", "SiegeScattergun3", "WarlordQuadLeg", "CataclysmRailgun", "ExtinctionLeg", "GodScattergun" }
local MESHES: { [string]: number } = { CataclysmRailgun = 6, CataclysmRailgunFull = 6, ExtinctionLeg = 15, ExtinctionLegFull = 15, GodScattergun = 6, GodScattergunFull = 6, JunkArchSpiderLeg = 15, JunkArchSpiderLeg2 = 15, JunkArchSpiderLeg3 = 15, JunkLauncher = 5, JunkLauncher2 = 5, JunkLauncher3 = 5, JunkLeg = 12, JunkLeg2 = 12, JunkLeg3 = 12, JunkMortar = 5, JunkMortar2 = 5, JunkMortar3 = 5, JunkQuadLeg = 12, JunkQuadLeg2 = 12, JunkQuadLeg3 = 12, JunkRailgun = 5, JunkRailgun2 = 5, JunkRailgun3 = 5, JunkScattergun = 5, JunkScattergun2 = 5, JunkScattergun3 = 5, JunkSpiderLeg = 15, JunkSpiderLeg2 = 14, JunkSpiderLeg3 = 15, MilitaryArchSpiderLeg2 = 15, MilitaryLauncher = 5, MilitaryLeg = 15, MilitaryMortar2 = 5, MilitaryRailgun = 5, MilitaryRailgun3 = 5, RiotLauncher = 5, RiotLauncher2 = 5, RiotLauncher3 = 5, RiotLeg = 15, RiotLeg2 = 15, RiotLeg3 = 15, RiotMortar = 5, RiotMortar3 = 5, RiotQuadLeg = 15, RiotQuadLeg3 = 15, RiotRailgun = 5, RiotRailgun2 = 5, RiotRailgun3 = 5, RiotScattergun = 5, RiotScattergun2 = 5, RiotScattergun3 = 5, SalvageArchSpiderLeg = 15, SalvageArchSpiderLeg2 = 15, SalvageArchSpiderLeg3 = 15, SalvageLauncher = 5, SalvageLauncher2 = 5, SalvageLauncher3 = 5, SalvageLeg = 15, SalvageLeg2 = 15, SalvageLeg3 = 15, SalvageMortar = 5, SalvageMortar2 = 5, SalvageMortar3 = 5, SalvageQuadLeg = 15, SalvageQuadLeg2 = 15, SalvageQuadLeg3 = 15, SalvageRailgun = 5, SalvageRailgun2 = 5, SalvageRailgun3 = 5, SalvageScattergun = 5, SalvageScattergun2 = 5, SalvageScattergun3 = 5, SalvageSpiderLeg = 15, SalvageSpiderLeg2 = 15, SalvageSpiderLeg3 = 15, SiegeLauncher = 5, SiegeRailgun = 5, SiegeRailgun3 = 5, SiegeScattergun2 = 5, SiegeScattergun3 = 5, StreetArchSpiderLeg3 = 12, StreetLauncher = 5, StreetLauncher2 = 5, StreetLauncher3 = 5, StreetLeg = 15, StreetLeg2 = 15, StreetLeg3 = 15, StreetMortar = 5, StreetMortar2 = 5, StreetMortar3 = 5, StreetQuadLeg = 12, StreetQuadLeg2 = 12, StreetQuadLeg3 = 12, StreetRailgun = 5, StreetRailgun2 = 5, StreetRailgun3 = 5, StreetScattergun = 5, StreetScattergun2 = 5, StreetScattergun3 = 5, StreetSpiderLeg = 12, StreetSpiderLeg2 = 12, WarlordQuadLeg = 15, WarlordQuadLegFull = 15 }
local ServerStorage = game:GetService("ServerStorage")
local models = game:GetService("ReplicatedStorage").PartModels
local function counts(): string
	local meshes = 0
	for _, item in models:GetDescendants() do
		if item:IsA("MeshPart") then
			meshes += 1
		end
	end
	return `{#models:GetChildren()} models, {meshes} meshes, {#models:GetDescendants()} descendants`
end
assert(not ServerStorage:FindFirstChild("WeakOld"), "ServerStorage.WeakOld is there already: an earlier run was not finished")
local missing = {}
for _, name in NAMES do
	if not models:FindFirstChild(name) then
		table.insert(missing, name)
	end
end
assert(#missing == 0, `these have no model yet, stop and report: {table.concat(missing, " ")}`)
print(`WEAK before: {counts()}`)
local before = #models:GetChildren()
local old = Instance.new("Folder")
old.Name, old.Parent = "WeakOld", ServerStorage
for _, name in NAMES do
	for _, each in { name, name .. "Full" } do
		-- A part of grades 1 to 6 has no full model any more. An old one goes too.
		local model = if MESHES[each] or not string.find(name, "Full$") then models:FindFirstChild(each) else nil
		if model then
			model.Parent = old
		end
	end
end
print(`WEAK moved {#old:GetChildren()} old models away, now the plugin builds the new ones`)
workspace:SetAttribute("BuildWeakModels", true)
task.spawn(function()
	local wanted = 0
	for _ in MESHES do
		wanted += 1
	end
	local since = os.clock()
	local there = 0
	while there < wanted and os.clock() - since < 900 do
		task.wait(2)
		there = 0
		for name in MESHES do
			if models:FindFirstChild(name) then
				there += 1
			end
		end
	end
	local wrong = {}
	for name, want in MESHES do
		local model, meshes = models:FindFirstChild(name), 0
		if model then
			for _, item in model:GetDescendants() do
				if item:IsA("MeshPart") then
					meshes += 1
					if item.MeshId == "" or math.min(item.Size.X, item.Size.Y, item.Size.Z) <= 0.001 then
						table.insert(wrong, `{name}.{item.Name} has no size`)
					end
				end
			end
		end
		if meshes ~= want then
			table.insert(wrong, `{name}: {meshes} of {want} meshes`)
		end
	end
	print(`WEAK after: {counts()}`)
	local expected = before - #old:GetChildren() + wanted
	if #models:GetChildren() ~= expected then
		table.insert(wrong, `PartModels has {#models:GetChildren()} models, expected {expected}`)
	end
	print(if #wrong == 0 then `WEAK ok: {there} of {wanted} models` else `WEAK WRONG, run undo.luau: {table.concat(wrong, ", ")}`)
end)

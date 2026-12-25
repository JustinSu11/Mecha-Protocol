-- Swaps the second set of rebuilt guns and legs and the repaired parts into this place. Run it in EDIT mode, with WeakSwap_1 to _4.rbxmx in the Plugins folder (they hold asset IDs
-- only and upload nothing). It stops before it changes anything if the place is not what it expects.
-- 1. moves the old models of these parts out of PartModels into ServerStorage.WeakOld
-- 2. lets the four plugins build the new ones side by side (it takes a while: Roblox loads every mesh once)
-- 3. checks every new model, and prints the counts
-- It never saves, and it prints WEAK ok or WEAK WRONG at the end, after up to 40 minutes. undo.luau puts the old models back. done.luau
-- deletes the old ones, after everything is checked.
local NAMES: { string } = { "CataclysmMortar2", "CataclysmScattergun2", "CataclysmScattergun3", "CataclysmSpiderLeg", "CataclysmSpiderLeg2", "ColossusArchSpiderLeg2", "ColossusMortar", "ColossusSpiderLeg2", "MilitaryArchSpiderLeg", "MilitaryArchSpiderLeg3", "MilitaryLauncher2", "MilitaryLauncher3", "MilitaryLeg2", "MilitaryLeg3", "MilitaryMortar", "MilitaryMortar3", "MilitaryQuadLeg", "MilitaryQuadLeg2", "MilitaryQuadLeg3", "MilitaryRailgun2", "MilitaryScattergun", "MilitaryScattergun2", "MilitaryScattergun3", "MilitarySpiderLeg", "MilitarySpiderLeg2", "MilitarySpiderLeg3", "RiotArchSpiderLeg", "RiotArchSpiderLeg2", "RiotArchSpiderLeg3", "RiotMortar2", "RiotQuadLeg2", "RiotSpiderLeg", "RiotSpiderLeg2", "RiotSpiderLeg3", "SiegeArchSpiderLeg", "SiegeArchSpiderLeg2", "SiegeArchSpiderLeg3", "SiegeLauncher2", "SiegeLauncher3", "SiegeLeg", "SiegeLeg2", "SiegeLeg3", "SiegeMortar", "SiegeMortar2", "SiegeMortar3", "SiegeQuadLeg", "SiegeQuadLeg2", "SiegeQuadLeg3", "SiegeRailgun2", "SiegeScattergun", "SiegeSpiderLeg2", "SiegeSpiderLeg3", "StreetArchSpiderLeg", "StreetArchSpiderLeg2", "StreetSpiderLeg3", "WarlordArchSpiderLeg", "WarlordArchSpiderLeg2", "WarlordArchSpiderLeg3", "WarlordLauncher2", "WarlordLauncher3", "WarlordLeg", "WarlordLeg2", "WarlordLeg3", "WarlordMortar", "WarlordMortar2", "WarlordQuadLeg2", "WarlordQuadLeg3", "WarlordRailgun", "WarlordRailgun2", "WarlordRailgun3", "WarlordScattergun", "WarlordScattergun2", "WarlordScattergun3", "WarlordSpiderLeg", "WarlordSpiderLeg2", "WarlordSpiderLeg3", "SiegeSpiderLeg", "WarlordMortar3", "ColossusLauncher", "ColossusLauncher2", "ColossusLauncher3", "ColossusRailgun", "ColossusRailgun2", "ColossusRailgun3", "ColossusScattergun", "ColossusScattergun2", "ColossusScattergun3", "ColossusMortar2", "ColossusMortar3", "ColossusLeg", "ColossusLeg2", "ColossusLeg3", "ColossusQuadLeg2", "ColossusQuadLeg3", "ColossusSpiderLeg", "ColossusSpiderLeg3", "ColossusArchSpiderLeg", "ColossusArchSpiderLeg3", "CataclysmLauncher", "CataclysmLauncher2", "CataclysmLauncher3", "CataclysmRailgun2", "CataclysmRailgun3", "CataclysmScattergun", "CataclysmMortar", "CataclysmMortar3", "CataclysmLeg", "CataclysmLeg2", "CataclysmLeg3", "CataclysmQuadLeg", "CataclysmQuadLeg2", "CataclysmQuadLeg3", "CataclysmSpiderLeg3", "CataclysmArchSpiderLeg", "CataclysmArchSpiderLeg2", "CataclysmArchSpiderLeg3", "ExtinctionLauncher", "ExtinctionLauncher2", "ExtinctionLauncher3", "ExtinctionRailgun", "ExtinctionRailgun2", "ExtinctionRailgun3", "ExtinctionScattergun", "ExtinctionScattergun2", "ExtinctionScattergun3", "ExtinctionMortar", "ExtinctionMortar2", "ExtinctionMortar3", "ExtinctionLeg2", "ExtinctionLeg3", "ExtinctionQuadLeg2", "ExtinctionQuadLeg3", "ExtinctionSpiderLeg", "ExtinctionSpiderLeg2", "ExtinctionSpiderLeg3", "ExtinctionArchSpiderLeg", "ExtinctionArchSpiderLeg2", "ExtinctionArchSpiderLeg3", "GodLauncher", "GodLauncher2", "GodLauncher3", "GodRailgun", "GodRailgun2", "GodRailgun3", "GodScattergun2", "GodScattergun3", "GodMortar", "GodMortar2", "GodMortar3", "GodLeg", "GodLeg2", "GodLeg3", "GodQuadLeg", "GodSpiderLeg", "GodSpiderLeg2", "GodArchSpiderLeg2", "ForbiddenLauncher", "ForbiddenLauncher2", "ForbiddenLauncher3", "ForbiddenRailgun2", "ForbiddenRailgun3", "ForbiddenScattergun", "ForbiddenScattergun3", "ForbiddenMortar", "ForbiddenMortar2", "ForbiddenMortar3", "ForbiddenLeg", "ForbiddenLeg2", "ForbiddenLeg3", "ForbiddenQuadLeg", "ForbiddenQuadLeg2", "ForbiddenQuadLeg3", "ForbiddenSpiderLeg", "ForbiddenSpiderLeg3", "ForbiddenArchSpiderLeg", "ForbiddenArchSpiderLeg2", "ForbiddenArchSpiderLeg3", "ExtinctionQuadLeg", "GodQuadLeg2", "GodQuadLeg3", "GodSpiderLeg3", "GodArchSpiderLeg3", "ForbiddenScattergun2", "CataclysmSkateLeg", "ColossusQuadLeg", "ColossusSkateLeg", "ExtinctionDrone", "ExtinctionFist", "ForbiddenBlink2", "ForbiddenEmp2", "ForbiddenRamPlate2", "ForbiddenShield2", "ForbiddenSpiderLeg2", "ForbiddenThruster2", "ForbiddenWheel2", "GodArchSpiderLeg", "GodFist", "GodShield", "MilitaryEmp", "RiotEmp", "RiotShield", "SalvageRepairBeam", "SalvageSeeker", "SiegeEmp", "StreetEmp", "WarlordLauncher", "WarlordReverseLeg", "WarlordReverseLeg2", "WarlordSkateLeg" }
local MESHES: { [string]: number } = { CataclysmArchSpiderLeg = 15, CataclysmArchSpiderLeg2 = 15, CataclysmArchSpiderLeg2Full = 15, CataclysmArchSpiderLeg3 = 15, CataclysmArchSpiderLeg3Full = 15, CataclysmArchSpiderLegFull = 15, CataclysmLauncher = 6, CataclysmLauncher2 = 6, CataclysmLauncher2Full = 6, CataclysmLauncher3 = 6, CataclysmLauncher3Full = 6, CataclysmLauncherFull = 6, CataclysmLeg = 15, CataclysmLeg2 = 15, CataclysmLeg2Full = 15, CataclysmLeg3 = 15, CataclysmLeg3Full = 15, CataclysmLegFull = 15, CataclysmMortar = 6, CataclysmMortar2 = 6, CataclysmMortar2Full = 6, CataclysmMortar3 = 6, CataclysmMortar3Full = 6, CataclysmMortarFull = 6, CataclysmQuadLeg = 15, CataclysmQuadLeg2 = 15, CataclysmQuadLeg2Full = 15, CataclysmQuadLeg3 = 15, CataclysmQuadLeg3Full = 15, CataclysmQuadLegFull = 15, CataclysmRailgun2 = 6, CataclysmRailgun2Full = 6, CataclysmRailgun3 = 6, CataclysmRailgun3Full = 6, CataclysmScattergun = 6, CataclysmScattergun2 = 6, CataclysmScattergun2Full = 6, CataclysmScattergun3 = 6, CataclysmScattergun3Full = 6, CataclysmScattergunFull = 6, CataclysmSkateLeg = 15, CataclysmSkateLegFull = 15, CataclysmSpiderLeg = 15, CataclysmSpiderLeg2 = 15, CataclysmSpiderLeg2Full = 15, CataclysmSpiderLeg3 = 15, CataclysmSpiderLeg3Full = 15, CataclysmSpiderLegFull = 15, ColossusArchSpiderLeg = 15, ColossusArchSpiderLeg2 = 15, ColossusArchSpiderLeg2Full = 15, ColossusArchSpiderLeg3 = 15, ColossusArchSpiderLeg3Full = 15, ColossusArchSpiderLegFull = 15, ColossusLauncher = 6, ColossusLauncher2 = 6, ColossusLauncher2Full = 6, ColossusLauncher3 = 6, ColossusLauncher3Full = 6, ColossusLauncherFull = 6, ColossusLeg = 15, ColossusLeg2 = 15, ColossusLeg2Full = 15, ColossusLeg3 = 15, ColossusLeg3Full = 15, ColossusLegFull = 15, ColossusMortar = 6, ColossusMortar2 = 6, ColossusMortar2Full = 6, ColossusMortar3 = 6, ColossusMortar3Full = 6, ColossusMortarFull = 6, ColossusQuadLeg = 13, ColossusQuadLeg2 = 15, ColossusQuadLeg2Full = 15, ColossusQuadLeg3 = 15, ColossusQuadLeg3Full = 15, ColossusQuadLegFull = 13, ColossusRailgun = 6, ColossusRailgun2 = 6, ColossusRailgun2Full = 6, ColossusRailgun3 = 6, ColossusRailgun3Full = 6, ColossusRailgunFull = 6, ColossusScattergun = 6, ColossusScattergun2 = 6, ColossusScattergun2Full = 6, ColossusScattergun3 = 6, ColossusScattergun3Full = 6, ColossusScattergunFull = 6, ColossusSkateLeg = 12, ColossusSkateLegFull = 12, ColossusSpiderLeg = 15, ColossusSpiderLeg2 = 15, ColossusSpiderLeg2Full = 15, ColossusSpiderLeg3 = 15, ColossusSpiderLeg3Full = 15, ColossusSpiderLegFull = 15, ExtinctionArchSpiderLeg = 15, ExtinctionArchSpiderLeg2 = 15, ExtinctionArchSpiderLeg2Full = 15, ExtinctionArchSpiderLeg3 = 15, ExtinctionArchSpiderLeg3Full = 15, ExtinctionArchSpiderLegFull = 15, ExtinctionDrone = 6, ExtinctionDroneFull = 6, ExtinctionFist = 15, ExtinctionFistFull = 15, ExtinctionFistLeft = 15, ExtinctionFistLeftFull = 15, ExtinctionLauncher = 6, ExtinctionLauncher2 = 6, ExtinctionLauncher2Full = 6, ExtinctionLauncher3 = 6, ExtinctionLauncher3Full = 6, ExtinctionLauncherFull = 6, ExtinctionLeg2 = 15, ExtinctionLeg2Full = 15, ExtinctionLeg3 = 15, ExtinctionLeg3Full = 15, ExtinctionMortar = 6, ExtinctionMortar2 = 6, ExtinctionMortar2Full = 6, ExtinctionMortar3 = 6, ExtinctionMortar3Full = 6, ExtinctionMortarFull = 6, ExtinctionQuadLeg = 15, ExtinctionQuadLeg2 = 15, ExtinctionQuadLeg2Full = 15, ExtinctionQuadLeg3 = 15, ExtinctionQuadLeg3Full = 15, ExtinctionQuadLegFull = 15, ExtinctionRailgun = 6, ExtinctionRailgun2 = 6, ExtinctionRailgun2Full = 6, ExtinctionRailgun3 = 6, ExtinctionRailgun3Full = 6, ExtinctionRailgunFull = 6, ExtinctionScattergun = 6, ExtinctionScattergun2 = 6, ExtinctionScattergun2Full = 6, ExtinctionScattergun3 = 6, ExtinctionScattergun3Full = 6, ExtinctionScattergunFull = 6, ExtinctionSpiderLeg = 15, ExtinctionSpiderLeg2 = 15, ExtinctionSpiderLeg2Full = 15, ExtinctionSpiderLeg3 = 15, ExtinctionSpiderLeg3Full = 15, ExtinctionSpiderLegFull = 15, ForbiddenArchSpiderLeg = 15, ForbiddenArchSpiderLeg2 = 15, ForbiddenArchSpiderLeg2Full = 15, ForbiddenArchSpiderLeg3 = 15, ForbiddenArchSpiderLeg3Full = 15, ForbiddenArchSpiderLegFull = 15, ForbiddenBlink2 = 6, ForbiddenBlink2Full = 6, ForbiddenEmp2 = 6, ForbiddenEmp2Full = 6, ForbiddenLauncher = 6, ForbiddenLauncher2 = 6, ForbiddenLauncher2Full = 6, ForbiddenLauncher3 = 6, ForbiddenLauncher3Full = 6, ForbiddenLauncherFull = 6, ForbiddenLeg = 15, ForbiddenLeg2 = 15, ForbiddenLeg2Full = 15, ForbiddenLeg3 = 15, ForbiddenLeg3Full = 15, ForbiddenLegFull = 15, ForbiddenMortar = 6, ForbiddenMortar2 = 6, ForbiddenMortar2Full = 6, ForbiddenMortar3 = 6, ForbiddenMortar3Full = 6, ForbiddenMortarFull = 6, ForbiddenQuadLeg = 15, ForbiddenQuadLeg2 = 15, ForbiddenQuadLeg2Full = 15, ForbiddenQuadLeg3 = 15, ForbiddenQuadLeg3Full = 15, ForbiddenQuadLegFull = 15, ForbiddenRailgun2 = 6, ForbiddenRailgun2Full = 6, ForbiddenRailgun3 = 6, ForbiddenRailgun3Full = 6, ForbiddenRamPlate2 = 6, ForbiddenRamPlate2Full = 6, ForbiddenScattergun = 6, ForbiddenScattergun2 = 6, ForbiddenScattergun2Full = 6, ForbiddenScattergun3 = 6, ForbiddenScattergun3Full = 6, ForbiddenScattergunFull = 6, ForbiddenShield2 = 6, ForbiddenShield2Full = 6, ForbiddenSpiderLeg = 15, ForbiddenSpiderLeg2 = 14, ForbiddenSpiderLeg2Full = 14, ForbiddenSpiderLeg3 = 15, ForbiddenSpiderLeg3Full = 15, ForbiddenSpiderLegFull = 15, ForbiddenThruster2 = 6, ForbiddenThruster2Full = 6, ForbiddenWheel2 = 6, ForbiddenWheel2Full = 6, GodArchSpiderLeg = 14, GodArchSpiderLeg2 = 15, GodArchSpiderLeg2Full = 15, GodArchSpiderLeg3 = 15, GodArchSpiderLeg3Full = 15, GodArchSpiderLegFull = 14, GodFist = 11, GodFistFull = 11, GodFistLeft = 11, GodFistLeftFull = 11, GodLauncher = 6, GodLauncher2 = 6, GodLauncher2Full = 6, GodLauncher3 = 6, GodLauncher3Full = 6, GodLauncherFull = 6, GodLeg = 15, GodLeg2 = 15, GodLeg2Full = 15, GodLeg3 = 15, GodLeg3Full = 15, GodLegFull = 15, GodMortar = 6, GodMortar2 = 6, GodMortar2Full = 6, GodMortar3 = 6, GodMortar3Full = 6, GodMortarFull = 6, GodQuadLeg = 15, GodQuadLeg2 = 15, GodQuadLeg2Full = 15, GodQuadLeg3 = 15, GodQuadLeg3Full = 15, GodQuadLegFull = 15, GodRailgun = 6, GodRailgun2 = 6, GodRailgun2Full = 6, GodRailgun3 = 6, GodRailgun3Full = 6, GodRailgunFull = 6, GodScattergun2 = 6, GodScattergun2Full = 6, GodScattergun3 = 6, GodScattergun3Full = 6, GodShield = 6, GodShieldFull = 6, GodSpiderLeg = 15, GodSpiderLeg2 = 15, GodSpiderLeg2Full = 15, GodSpiderLeg3 = 15, GodSpiderLeg3Full = 15, GodSpiderLegFull = 15, MilitaryArchSpiderLeg = 15, MilitaryArchSpiderLeg3 = 15, MilitaryEmp = 5, MilitaryLauncher2 = 5, MilitaryLauncher3 = 5, MilitaryLeg2 = 15, MilitaryLeg3 = 15, MilitaryMortar = 5, MilitaryMortar3 = 5, MilitaryQuadLeg = 15, MilitaryQuadLeg2 = 15, MilitaryQuadLeg3 = 15, MilitaryRailgun2 = 5, MilitaryScattergun = 5, MilitaryScattergun2 = 5, MilitaryScattergun3 = 5, MilitarySpiderLeg = 15, MilitarySpiderLeg2 = 15, MilitarySpiderLeg3 = 15, RiotArchSpiderLeg = 15, RiotArchSpiderLeg2 = 15, RiotArchSpiderLeg3 = 15, RiotEmp = 5, RiotMortar2 = 5, RiotQuadLeg2 = 15, RiotShield = 5, RiotSpiderLeg = 15, RiotSpiderLeg2 = 15, RiotSpiderLeg3 = 15, SalvageRepairBeam = 5, SalvageRepairBeamLeft = 5, SalvageSeeker = 5, SalvageSeekerLeft = 5, SiegeArchSpiderLeg = 15, SiegeArchSpiderLeg2 = 15, SiegeArchSpiderLeg3 = 15, SiegeEmp = 5, SiegeLauncher2 = 5, SiegeLauncher3 = 5, SiegeLeg = 15, SiegeLeg2 = 15, SiegeLeg3 = 15, SiegeMortar = 5, SiegeMortar2 = 5, SiegeMortar3 = 5, SiegeQuadLeg = 15, SiegeQuadLeg2 = 15, SiegeQuadLeg3 = 15, SiegeRailgun2 = 5, SiegeScattergun = 5, SiegeSpiderLeg = 15, SiegeSpiderLeg2 = 15, SiegeSpiderLeg3 = 15, StreetArchSpiderLeg = 12, StreetArchSpiderLeg2 = 12, StreetEmp = 5, StreetSpiderLeg3 = 12, WarlordArchSpiderLeg = 15, WarlordArchSpiderLeg2 = 15, WarlordArchSpiderLeg2Full = 15, WarlordArchSpiderLeg3 = 15, WarlordArchSpiderLeg3Full = 15, WarlordArchSpiderLegFull = 15, WarlordLauncher = 5, WarlordLauncher2 = 6, WarlordLauncher2Full = 6, WarlordLauncher3 = 6, WarlordLauncher3Full = 6, WarlordLauncherFull = 5, WarlordLeg = 15, WarlordLeg2 = 15, WarlordLeg2Full = 15, WarlordLeg3 = 15, WarlordLeg3Full = 15, WarlordLegFull = 15, WarlordMortar = 6, WarlordMortar2 = 6, WarlordMortar2Full = 6, WarlordMortar3 = 6, WarlordMortar3Full = 6, WarlordMortarFull = 6, WarlordQuadLeg2 = 15, WarlordQuadLeg2Full = 15, WarlordQuadLeg3 = 15, WarlordQuadLeg3Full = 15, WarlordRailgun = 6, WarlordRailgun2 = 6, WarlordRailgun2Full = 6, WarlordRailgun3 = 6, WarlordRailgun3Full = 6, WarlordRailgunFull = 6, WarlordReverseLeg = 14, WarlordReverseLeg2 = 15, WarlordReverseLeg2Full = 15, WarlordReverseLegFull = 14, WarlordScattergun = 6, WarlordScattergun2 = 6, WarlordScattergun2Full = 6, WarlordScattergun3 = 6, WarlordScattergun3Full = 6, WarlordScattergunFull = 6, WarlordSkateLeg = 11, WarlordSkateLegFull = 11, WarlordSpiderLeg = 15, WarlordSpiderLeg2 = 15, WarlordSpiderLeg2Full = 15, WarlordSpiderLeg3 = 15, WarlordSpiderLeg3Full = 15, WarlordSpiderLegFull = 15 }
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
	-- A part of grades 1 to 6 has no full model any more. An old one goes too. Left is the model for the left side of a mech.
	for _, each in { name, name .. "Full", name .. "Left", name .. "LeftFull" } do
		local model = models:FindFirstChild(each)
		if model then
			model.Parent = old
		end
	end
end
print(`WEAK moved {#old:GetChildren()} old models away, now the plugins build the new ones`)
-- Each plugin has a signal of its own and clears it when it starts. One signal for all would be gone before the others read it.
local PLUGINS = 4
for number = 1, PLUGINS do
	workspace:SetAttribute(`BuildWeakParts2_{number}`, true)
end
task.spawn(function()
	local wanted = 0
	for _ in MESHES do
		wanted += 1
	end
	task.wait(10)
	local asleep = {}
	for number = 1, PLUGINS do
		local signal = `BuildWeakParts2_{number}`
		if workspace:GetAttribute(signal) ~= nil then
			workspace:SetAttribute(signal, nil)
			table.insert(asleep, `WeakSwap_{number}`)
		end
	end
	if #asleep > 0 then
		print(`WEAK WRONG, these plugins are not loaded: {table.concat(asleep, " ")}. Close without saving, add them, start again`)
		return
	end
	print("WEAK all plugins are building")
	local since = os.clock()
	local there = 0
	while there < wanted and os.clock() - since < 2400 do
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

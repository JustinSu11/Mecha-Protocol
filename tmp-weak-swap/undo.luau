-- Puts the old models back that swap.luau moved away. Run it in EDIT mode.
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
local old = ServerStorage.WeakOld
for name in MESHES do
	local model = models:FindFirstChild(name)
	if model then
		model:Destroy()
	end
end
for _, model in old:GetChildren() do
	model.Parent = models
end
old:Destroy()
print(`WEAK undone: {counts()}`)

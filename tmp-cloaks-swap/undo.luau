-- Takes the 18 cloaking models out again. Run it in EDIT mode.
local MESHES: { [string]: number } = {
	CataclysmCloak = 6,
	CataclysmCloakFull = 6,
	ColossusCloak = 6,
	ColossusCloakFull = 6,
	ExtinctionCloak = 6,
	ExtinctionCloakFull = 6,
	ForbiddenCloak = 6,
	ForbiddenCloakFull = 6,
	GodCloak = 6,
	GodCloakFull = 6,
	JunkCloak = 5,
	MilitaryCloak = 5,
	RiotCloak = 5,
	SalvageCloak = 5,
	SiegeCloak = 5,
	StreetCloak = 5,
	WarlordCloak = 6,
	WarlordCloakFull = 6,
}
local models = game:GetService("ReplicatedStorage").PartModels
local function counts(): string
	local meshes = 0
	for _, item in models:GetDescendants() do
		meshes += if item:IsA("MeshPart") then 1 else 0
	end
	return `{#models:GetChildren()} models, {meshes} meshes, {#models:GetDescendants()} descendants`
end
for name in MESHES do
	local model = models:FindFirstChild(name)
	if model and model:GetAttribute("FromKit") then
		model:Destroy()
	end
end
print(`CLOAK undone: {counts()}`)

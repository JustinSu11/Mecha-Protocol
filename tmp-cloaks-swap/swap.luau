-- Puts the 18 models of the 12 cloaking parts into this place. Run it in EDIT mode, with CloakSwap.rbxmx in the Plugins folder (it holds
-- asset IDs only and uploads nothing). None of these parts had a model before, so nothing gets replaced. It never saves. Read the
-- console until CLOAK ok or CLOAK WRONG, 1 to 5 minutes. undo.luau takes the models out again.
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
local before, wanted = #models:GetChildren(), 0
for name in MESHES do
	wanted += 1
	assert(not models:FindFirstChild(name), `{name} has a model already, stop and report`)
end
print(`CLOAK before: {counts()}`)
workspace:SetAttribute("BuildCloakModels", true)
task.spawn(function()
	local since, there = os.clock(), 0
	while there < wanted and os.clock() - since < 600 do
		task.wait(2)
		there = 0
		for name in MESHES do
			there += if models:FindFirstChild(name) then 1 else 0
		end
	end
	local wrong = {}
	for name, want in MESHES do
		local model, meshes = models:FindFirstChild(name), 0
		for _, item in if model then model:GetDescendants() else {} do
			if item:IsA("MeshPart") then
				meshes += 1
				if item.MeshId == "" or math.min(item.Size.X, item.Size.Y, item.Size.Z) <= 0.001 then
					table.insert(wrong, `{name}.{item.Name} has no size`)
				end
			end
		end
		if meshes ~= want then
			table.insert(wrong, `{name}: {meshes} of {want} meshes`)
		end
	end
	if #models:GetChildren() ~= before + wanted then
		table.insert(wrong, `PartModels has {#models:GetChildren()} models, expected {before + wanted}`)
	end
	print(`CLOAK after: {counts()}`)
	print(
		if #wrong == 0
			then `CLOAK ok: {there} of {wanted} models`
			else `CLOAK WRONG, run undo.luau: {table.concat(wrong, ", ")}`
	)
end)

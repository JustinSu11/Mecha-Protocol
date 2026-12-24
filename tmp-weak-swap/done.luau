-- Deletes the old models that swap.luau moved away, once everything is checked. Run it in EDIT mode, right before the save.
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
ServerStorage.WeakOld:Destroy()
print(`WEAK done: {counts()}`)

-- Puts the marked copies in place of the old models. The old ones move to ServerStorage.OldPartModels.BeforeSpinners.
-- `copies` is what models/parts/spinners.luau returned, after spinners-check.luau passed on it.
local function install(source, copies, storage)
	local old = storage:FindFirstChild("OldPartModels") or Instance.new("Folder")
	old.Name = "OldPartModels"
	old.Parent = storage
	assert(not old:FindFirstChild("BeforeSpinners"), "BeforeSpinners is there already: this ran before")
	local kept = Instance.new("Folder")
	kept.Name = "BeforeSpinners"
	kept.Parent = old
	local count = 0
	for _, copy in copies:GetChildren() do
		source:FindFirstChild(copy.Name).Parent = kept
		copy.Parent = source
		count += 1
	end
	return count
end

return install

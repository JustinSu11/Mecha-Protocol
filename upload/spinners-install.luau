-- Puts the marked copies in place of the old models. The old ones move to ServerStorage.OldPartModels.BeforeSpinners.
-- `copies` is what models/parts/spinners.luau returned, after spinners-check.luau passed on it. `oldColossus` is the copy of the
-- old ColossusTrack from step 4, and `belts` the TrackBelts model, which no player needs to load.
local function install(source, copies, storage, oldColossus, belts)
	local old = storage:FindFirstChild("OldPartModels") or Instance.new("Folder")
	old.Name = "OldPartModels"
	old.Parent = storage
	assert(not old:FindFirstChild("BeforeSpinners"), "BeforeSpinners is there already: this ran before")
	local kept = Instance.new("Folder")
	kept.Name = "BeforeSpinners"
	kept.Parent = old
	local count = 0
	for _, copy in copies:GetChildren() do
		local now = source:FindFirstChild(copy.Name)
		if copy.Name == "ColossusTrack" then
			-- The one without any belt was only a step on the way.
			now:Destroy()
			now = oldColossus
		end
		now.Parent = kept
		copy.Parent = source
		count += 1
	end
	belts.Parent = kept
	return count
end

return install

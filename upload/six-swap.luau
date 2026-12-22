-- Swaps six models for new copies made from the old ones. The six in use now move to OldPartModels.BeforeFanMarks.
-- `build` and `check` are what spinners.luau and spinners-check.luau return. Changes nothing if the check fails.
local SIX = { "RiotTrack", "JunkHoverPad", "SalvageHoverPad", "StreetHoverPad", "MilitaryHoverPad", "SiegeHoverPad" }

return function(models, storage, build, check)
	local old = storage.OldPartModels
	assert(not old:FindFirstChild("BeforeFanMarks"), "BeforeFanMarks is there already: this ran before")
	local before = old.BeforeSpinners
	local copies = build(before, before.TrackBelts)
	for _, copy in copies:GetChildren() do
		if not table.find(SIX, copy.Name) then
			copy:Destroy()
		end
	end
	assert(#copies:GetChildren() == #SIX, "not all six were built")
	local ok, report = check(before, copies)
	assert(ok, report)
	for _, name in SIX do
		assert(models:FindFirstChild(name), name)
	end
	local kept = Instance.new("Folder")
	kept.Name = "BeforeFanMarks"
	kept.Parent = old
	for _, name in SIX do
		models[name].Parent = kept
		copies[name].Parent = models
	end
	return report
end

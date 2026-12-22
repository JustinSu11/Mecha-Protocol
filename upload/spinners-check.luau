-- Compares the marked copies with the models they come from. Changes nothing. Returns true and a report, or false and what is off.
-- Only these pieces may be new: Spoke (two on each track wheel), ExhaustBlade and ExhaustHub (a fan under a closed hover pad), and
-- Belt (4 on a track, 8 on MilitaryTrack).
local NEW = { Spoke = true, ExhaustBlade = true, ExhaustHub = true, Belt = true }
-- The still links that the moving ones replace: these names, and how many of them, may be missing.
local GONE = {
	JunkTrack = { 6, "%a+Shoe%d" },
	SalvageTrack = { 6, "%a+Shoe%d" },
	StreetTrack = { 5, "Shoe" },
	SiegeTrack = { 7, "Plate" },
	WarlordTrack = { 9, "Tread", "Shoe", "TreadShoe" },
	CataclysmTrack = { 11, "Grouser", "Ripper" },
	ExtinctionTrack = { 5, "FusedTread" },
	ForbiddenTrack = { 9, "Shoe", "Cleat" },
	GodTrack = { 5, "Shoe" },
}
local FAR = 0.01

local function isGone(id, name)
	for index, pattern in GONE[id] or {} do
		if index > 1 and name:match("^" .. pattern .. "$") then
			return true
		end
	end
	return false
end

local function pieces(model, gone)
	local list = {}
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") and not NEW[item.Name] then
			if isGone(gone.id, item.Name) then
				gone.count += 1
			else
				table.insert(list, item)
			end
		end
	end
	return list
end

local function check(source, copies)
	local wrong, report = {}, {}
	for _, copy in copies:GetChildren() do
		local id = copy.Name
		local original = source:FindFirstChild(id)
		local before, after = { id = id, count = 0 }, { id = id, count = 0 }
		local old, new = pieces(original, before), pieces(copy, after)
		local function off(what)
			table.insert(wrong, `{id}: {what}`)
		end
		local expected = if GONE[id] then GONE[id][1] else 0
		if before.count ~= expected or after.count ~= 0 then
			off(`{before.count} still links before and {after.count} after, expected {expected} and 0`)
		end
		local belts = 0
		for _, item in copy:GetDescendants() do
			belts += if item:GetAttribute("Belt") then 1 else 0
		end
		local wanted = if id == "MilitaryTrack" then 8 elseif id:match("Track$") then 4 else 0
		if belts ~= wanted then
			off(`{belts} belt pieces, expected {wanted}`)
		end
		if #old ~= #new then
			off(`{#old} old pieces, {#new} in the copy`)
		end
		if not copy.PrimaryPart or copy.PrimaryPart.Name ~= original.PrimaryPart.Name then
			off("PrimaryPart differs")
		end
		local from, to = original.PrimaryPart.CFrame, copy.PrimaryPart.CFrame
		for index, a in old do
			local b = new[index]
			if not b then
				break
			end
			if a.Name ~= b.Name or a.Parent.Name ~= b.Parent.Name then
				off(`{a.Parent.Name}.{a.Name} became {b.Parent.Name}.{b.Name}`)
			end
			if a.Size ~= b.Size or a.Color ~= b.Color or a.Material ~= b.Material or a.Transparency ~= b.Transparency then
				off(`{a.Name}: size, color, material or transparency differs`)
			end
			local at, now = from:ToObjectSpace(a.CFrame), to:ToObjectSpace(b.CFrame)
			if b:GetAttribute("Fan") then
				-- A blade turns about the pad's middle, and an offset draws it where it was.
				if not a:IsA("Part") or a.Shape ~= Enum.PartType.Block then
					off(`{a.Name}: only a block can be drawn with an offset`)
				end
				local mesh = b:FindFirstChildWhichIsA("DataModelMesh")
				now *= CFrame.new(if mesh then mesh.Offset else Vector3.zero)
			end
			if
				(at.Position - now.Position).Magnitude > FAR
				or (at.RightVector - now.RightVector).Magnitude > FAR
				or (at.UpVector - now.UpVector).Magnitude > FAR
			then
				off(`{a.Name}: drawn in another place`)
			end
		end
		local rollers, fans, added = 0, 0, 0
		for _, item in copy:GetDescendants() do
			rollers += if item:GetAttribute("Roller") then 1 else 0
			fans += if item:GetAttribute("Fan") then 1 else 0
			added += if NEW[item.Name] and item:IsA("BasePart") then 1 else 0
		end
		if rollers + fans == 0 then
			off("nothing is marked")
		end
		table.insert(report, `{id}: {rollers} rolling, {fans} spinning, {added} new pieces, {#old} old ones the same`)
	end
	table.sort(report)
	if #wrong > 0 then
		return false, table.concat(wrong, "\n")
	end
	return true, table.concat(report, "\n")
end

return check

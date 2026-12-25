-- Takes the nine old copies of the map, hangar and docks out of ServerStorage. Justin said yes on 25 December, 07:26 UTC.
-- Run it in Edit. As it is, it only looks. DELETE = true deletes, and only when nothing stands in the way.
-- In the shared place: only after a backup save, on the alpha thread's word.
local DELETE = false
local NAMES = {
	"BeforeWastelandV2",
	"BeforeWastelandV4",
	"BeforeWastelandV5",
	"BeforeWastelandV6",
	"BeforeModularV3",
	"BeforeTerrainV7",
	"BeforeMeshV8",
	"BeforeDock01",
	"BeforeCraneFix",
}
local ServerStorage = game:GetService("ServerStorage")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local partModels = ReplicatedStorage:FindFirstChild("PartModels")

local before = #ServerStorage:GetDescendants()
local copies: { Instance } = {}
local wrong = 0
for _, name in NAMES do
	local found = 0
	for _, copy in ServerStorage:GetChildren() do
		if copy.Name ~= name then
			continue
		end
		found += 1
		table.insert(copies, copy)
		local parts, scripts, models = 0, 0, 0
		for _, item in copy:GetDescendants() do
			if item:IsA("LuaSourceContainer") then
				scripts += 1
			elseif item:IsA("BasePart") then
				parts += 1
			elseif item:IsA("Model") and partModels and partModels:FindFirstChild(item.Name) then
				models += 1
			end
		end
		print(
			"COPY",
			name,
			`{#copy:GetDescendants() + 1} items, {parts} parts, {scripts} scripts, {models} named like a mech part`
		)
		for _, child in copy:GetChildren() do
			print("COPY   in it:", child.Name, child.ClassName, #child:GetDescendants() + 1)
		end
		if scripts > 0 or models > 0 then
			wrong += 1
			warn(
				"COPY WRONG",
				name,
				"holds something that is not only a copy of the map. Leave it alone and tell the alpha thread."
			)
		end
	end
	if found ~= 1 then
		print("COPY", name, `is there {found} times`)
	end
end

-- Something outside that points into a copy would lose what it points to.
local function inCopy(item: Instance): boolean
	for _, copy in copies do
		if item == copy or item:IsDescendantOf(copy) then
			return true
		end
	end
	return false
end
for _, place in
	{ workspace, ReplicatedStorage, ServerStorage, game:GetService("ServerScriptService"), game:GetService("Lighting") }
do
	for _, item in place:GetDescendants() do
		local target: Instance? = nil
		if item:IsA("ObjectValue") then
			target = item.Value
		elseif item:IsA("Model") then
			target = item.PrimaryPart
		elseif item:IsA("WeldConstraint") then
			target = item.Part1
		end
		if target and inCopy(target) and not inCopy(item) then
			wrong += 1
			warn("COPY WRONG", item:GetFullName(), "points into a copy:", target:GetFullName())
		end
	end
end

if not DELETE then
	print("COPY looked", #copies, "copies,", wrong, "in the way. Nothing deleted.")
elseif wrong > 0 then
	warn("COPY not deleted,", wrong, "in the way.")
else
	for _, copy in copies do
		copy:Destroy()
	end
	print("COPY done", `{before} items in ServerStorage before, {#ServerStorage:GetDescendants()} now`)
	for _, name in
		{
			"LevelKits",
			"ScrapyardKit",
			"PilotLooks",
			"HangarLeftovers",
			"OriginalRangeBays",
			"ModulePieces",
			"MapBuild",
			"OldPartModels",
		}
	do
		print("COPY   still there:", name, ServerStorage:FindFirstChild(name) ~= nil)
	end
end

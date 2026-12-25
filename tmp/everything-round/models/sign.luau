-- What a model looks like, as one short text. The same words come out in Studio and in Lune.
local function sign(model): string
	local lines = {}
	local function number(value: number): string
		return string.format("%.1f", value + 0)
	end
	local function add(item, isTop: boolean)
		local line = `{if isTop then "" else item.Parent.Name}/{item.Name}:{item.ClassName}`
		if item:IsA("BasePart") then
			local size, at = item.Size, item.CFrame.Position
			line ..= `|{number(size.X)},{number(size.Y)},{number(size.Z)}|{number(at.X)},{number(at.Y)},{number(at.Z)}|{item.Material.Name}`
			line ..= `|{number(item.Transparency * 10)}`
		end
		if item.ClassName == "MeshPart" then
			line ..= `|{string.match(tostring(item.MeshId), "%d+$") or ""}`
		end
		table.insert(lines, (string.gsub(line, "%-0%.0", "0.0")))
	end
	add(model, true)
	for _, item in model:GetDescendants() do
		add(item, false)
	end
	table.sort(lines)
	local text = table.concat(lines, "\n")
	local a, b = 5381, 0
	for index = 1, #text do
		local byte = string.byte(text, index)
		a = (a * 33 + byte) % 4294967296
		b = (b * 31 + byte + index % 251) % 4294967296
	end
	return string.format("%08x%08x", a, b)
end
-- Folders whose children are compared one by one.
local FOLDERS = {
	{ "ReplicatedStorage", "PartModels" },
	{ "ReplicatedStorage", "LookModels" },
	{ "ReplicatedStorage", "CrateModels" },
	{ "ReplicatedStorage", "CrateCases" },
	{ "ReplicatedStorage", "GradeEffects" },
	{ "ServerStorage", "PilotLooks" },
}

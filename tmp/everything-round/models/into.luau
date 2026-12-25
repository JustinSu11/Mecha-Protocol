-- Puts the models that read.luau printed into a map file: a model of the same name goes out, the read one comes in.
-- lune run tmp/everything-round/models/into.luau <map.rbxl> <text file with all pieces in a row> <new file.rbxl>
local fs = require("@lune/fs")
local process = require("@lune/process")
local roblox = require("@lune/roblox")

local mapPath, textPath, outPath = table.unpack(process.args)
assert(mapPath and textPath and outPath, "needed: map, text and new file")
assert(not fs.isFile(outPath), "the new file already exists: " .. outPath)
local map = roblox.deserializePlace(fs.readFile(mapPath))
local text = string.gsub(fs.readFile(textPath), "%s", "")
-- Base64, because Lune has no decoder for it.
local VALUE = {}
for index, letter in string.split("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/", "") do
	VALUE[string.byte(letter)] = index - 1
end
local function decode(letters: string): buffer
	assert(#letters % 4 == 0, `the text has {#letters} letters, a piece is missing`)
	local padding = if string.sub(letters, -2) == "==" then 2 elseif string.sub(letters, -1) == "=" then 1 else 0
	local bytes = #letters / 4 * 3
	local result = buffer.create(bytes)
	for index = 0, #letters / 4 - 1 do
		local bits = 0
		for offset = 1, 4 do
			local byte = string.byte(letters, index * 4 + offset)
			assert(VALUE[byte] or byte == 61, `letter {index * 4 + offset} is not part of the text`)
			bits = bits * 64 + (VALUE[byte] or 0)
		end
		buffer.writeu8(result, index * 3, bit32.rshift(bits, 16))
		buffer.writeu8(result, index * 3 + 1, bit32.band(bit32.rshift(bits, 8), 255))
		buffer.writeu8(result, index * 3 + 2, bit32.band(bits, 255))
	end
	local whole = buffer.create(bytes - padding)
	buffer.copy(whole, 0, result, 0, bytes - padding)
	return whole
end
local WHERE = { PilotLooks = "ServerStorage" }
for _, folder in roblox.deserializeModel(buffer.tostring(decode(text))) do
	local service = map:GetService(WHERE[folder.Name] or "ReplicatedStorage")
	local target = service:FindFirstChild(folder.Name)
	if not target then
		target = roblox.Instance.new("Folder")
		target.Name = folder.Name
		target.Parent = service
	end
	local before, added = #target:GetChildren(), 0
	for _, model in folder:GetChildren() do
		local old = target:FindFirstChild(model.Name)
		if old then
			old:Destroy()
		else
			added += 1
		end
		local copy = model:Clone()
		copy.Parent = target
		assert(#copy:GetDescendants() == #model:GetDescendants(), model.Name .. " was not copied whole")
	end
	assert(#target:GetChildren() == before + added, folder.Name .. " doesn't add up")
	print(
		`INTO {folder.Name}: {before} before, {added} new, {#folder:GetChildren() - added} replaced, {#target:GetChildren()} now`
	)
end
fs.writeFile(outPath, roblox.serializePlace(map))
print("INTO ok:", outPath)

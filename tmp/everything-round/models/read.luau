-- READ ONLY, in Edit in the shared place: finds the models that a local map file doesn't have or has in an older state, and prints them as
-- text. pick.luau fills in the list. PART = 0 prints only what it found, PART = 1, 2, ... prints that piece of the text.
local PART = 0
local PIECE = 60000
-- These come from packages of their own.
local LATER = { "Rotor", "Wing", "Cloak" }
--[[SIGN AND LIST]]
local old = {}
for name, value in string.gmatch(LIST, "([^\n]+)=(%x+)\n") do
	old[name] = value
end
local out, found, extra, later = {}, {}, {}, 0
for _, path in FOLDERS do
	local folder = game:GetService(path[1]):FindFirstChild(path[2])
	if not folder then
		table.insert(extra, `{path[2]} isn't in the shared place`)
		continue
	end
	local copy = Instance.new("Folder")
	copy.Name = path[2]
	for _, model in folder:GetChildren() do
		local name = `{path[2]}/{model.Name}`
		local value = sign(model)
		if old[name] ~= value then
			local isLater = false
			for _, word in LATER do
				isLater = isLater or old[name] == nil and string.find(model.Name, word, 1, true) ~= nil
			end
			if isLater then
				later += 1
			else
				table.insert(found, name .. if old[name] then " (other)" else " (new)")
				model:Clone().Parent = copy
			end
		end
		old[name] = nil
	end
	if #copy:GetChildren() > 0 then
		table.insert(out, copy)
	end
end
for name in old do
	table.insert(extra, `{name} is only in the map file`)
end
table.sort(found)
table.sort(extra)
if #out == 0 then
	print("READ nothing differs")
	return
end
local data = game:GetService("SerializationService"):SerializeInstancesAsync(out)
local text = buffer.tostring(game:GetService("EncodingService"):Base64Encode(data))
local pieces = math.ceil(#text / PIECE)
if PART == 0 then
	print(`READ {#found} models, {#text} letters, {pieces} pieces, {later} rotors, wings and cloaks left out`)
	print("READ found: " .. table.concat(found, ", "))
	print("READ extra: " .. table.concat(extra, ", "))
else
	print(string.sub(text, (PART - 1) * PIECE + 1, PART * PIECE))
end

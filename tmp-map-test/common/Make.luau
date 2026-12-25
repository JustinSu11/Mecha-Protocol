--!nocheck
-- For the test copy only. Builds the wrecks from the uploaded models and pictures, once in a session.
local HttpService = game:GetService("HttpService")
local Box = script.Parent
local made

local function text(name)
	local folder, all = Box.Pack[name], {}
	for index = 1, #folder:GetChildren() do
		all[index] = folder[tostring(index)].Value
	end
	return table.concat(all)
end

return function()
	if made then
		return made
	end
	local began = os.clock()
	local list, ids = HttpService:JSONDecode(text("list")), HttpService:JSONDecode(text("ids"))
	local meshes, looks, far = require(Box.Assets)(list, ids, Box:GetAttribute("MapName"))
	made = require(Box.Wrecks)(list, meshes, looks, far)
	local count = 0
	for _ in meshes do
		count += 1
	end
	print(`{count} meshes loaded in {math.round(os.clock() - began)} seconds`)
	return made
end

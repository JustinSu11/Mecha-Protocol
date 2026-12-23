-- Puts one package in the test copy: harness edits, old models moved aside, and the package's own build code with uploads blocked.
-- lune run mkpkg.luau <in.rbxl> <package folder> <out.rbxl> <Loads, comma separated part IDs>
local fs = require("@lune/fs") local process = require("@lune/process") local roblox = require("@lune/roblox")
local input, pkg, out, ids = table.unpack(process.args)
assert(not fs.isFile(out), "exists: " .. out)
local place = roblox.deserializePlace(fs.readFile(input))
local function edit(inst, from, to)
	local a, b = string.find(inst.Source, from, 1, true) assert(a, "missing: " .. from)
	assert(not string.find(inst.Source, from, b + 1, true), "twice: " .. from)
	inst.Source = string.sub(inst.Source, 1, a - 1) .. to .. string.sub(inst.Source, b + 1)
end
-- Step 2: the old models of these names move aside.
local pm, server = place:GetService("ReplicatedStorage").PartModels, place:GetService("ServerStorage")
local olds = server.OldPartModels
local before = olds:FindFirstChild("BeforeDefense")
if not before then before = roblox.Instance.new("Folder") before.Name = "BeforeDefense" before.Parent = olds end
local moved = {}
for name in string.gmatch(fs.readFile(pkg .. "/names.txt"), "%w+") do
	for _, one in { name, name .. "Full" } do local m = pm:FindFirstChild(one) if m then m.Parent = before table.insert(moved, one) end end
end
print("moved", #moved, table.concat(moved, " "))
-- The package's build code as a module, without the part that starts it, and without any way to upload.
local file = roblox.deserializeModel(fs.readFile(pkg .. "/" .. process.args[5]))[1]
local source = file.Main.Source
local stop = assert(string.find(source, 'local RunService = game:GetService("RunService")', 1, true))
source = string.sub(source, 1, stop - 1)
source = "local plugin = { GetSetting = function() return nil end, SetSetting = function() end }\n" .. source .. "\nreturn main\n"
local count
source, count = string.gsub(source, "AssetService:CreateAssetAsync%(", "error(\"uploads are blocked here\", ")
assert(count == 2, "upload calls found: " .. count)
local holder = roblox.Instance.new("Folder") holder.Name = "DefensePkg2"
local module = roblox.Instance.new("ModuleScript") module.Name = "Main" module.Source = source module.Parent = holder
file.Jobs:Clone().Parent = holder
holder.Parent = server
fs.writeFile(out, roblox.serializePlace(place)) print("wrote", out)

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
local mt = place:GetService("ServerScriptService").Server.MechTest
edit(mt, "\tlocal function start(player: Player)", [[
	local function testBuild(which: string?): any
		local b = {} :: any
		for _, one in string.split(which or workspace:GetAttribute("Build"), ";") do
			local id, x, y, z, face, turn = string.match(one, "(%w+):(%-?%d+),(%-?%d+),(%-?%d+),(%d),?(%d?)")
			if id then
				table.insert(b, { id = id, cell = { x = tonumber(x), y = tonumber(y), z = tonumber(z) }, face = tonumber(face), turn = tonumber(turn), grid = if #b == 0 then 10 else nil })
			end
		end
		return (require(ReplicatedStorage.Shared.MechLayout).tidy(b))
	end
	local function bunch(i: number): CFrame
		local gap = workspace:GetAttribute("Gap") or 130
		local at = workspace:GetAttribute("BunchAt") + Vector3.new((i % 4 - 1.5) * gap, 0, (i // 4) * gap)
		local rp = RaycastParams.new() rp.FilterType = Enum.RaycastFilterType.Exclude rp.FilterDescendantsInstances = { folder }
		local hit = workspace:Raycast(at + Vector3.new(0, 60, 0), Vector3.new(0, -400, 0), rp)
		return CFrame.new(if hit then hit.Position else at)
	end
	local function start(player: Player)]])
edit(mt, "local build = save.builds[save.selected]", "local build = testBuild()")
edit(mt, "local mech = MechAssembly.create(build, nextGround())\n\t\t\tmech.Name = tostring", "local mech = MechAssembly.create(build, bunch(15))\n\t\t\tmech.Name = tostring")
edit(mt, "\t\tplayer.CharacterAdded:Connect(drive)", "\t\tworkspace:GetAttributeChangedSignal('Rebuild'):Connect(function() if player.Character then drive(player.Character) end end)\n\t\tplayer.CharacterAdded:Connect(drive)")
edit(mt, "local load = LoadTestBuild()", "local loads = string.split(workspace:GetAttribute('Loads'), '|')")
edit(mt, "local mech = MechAssembly.create(load, nextGround())", "local load = testBuild(loads[(index - 1) % #loads + 1])\n\t\tlocal mech = MechAssembly.create(load, bunch(index - 1))")
edit(mt, "local direction = Vector3.new(math.cos(angle), 0, math.sin(angle))", 'local direction = if workspace:GetAttribute("Walk") then Vector3.new(math.cos(angle), 0, math.sin(angle)) else Vector3.zero')
local ws = place:GetService("Workspace")
local loads = string.split((string.gsub(fs.readFile(process.args[4]), "%s+$", "")), "\n")
ws:SetAttribute("Loads", table.concat(loads, "|")) ws:SetAttribute("Build", loads[1])
ws:SetAttribute("MechTest", #loads) ws:SetAttribute("Gap", 130) ws:SetAttribute("BuildKitModels", nil)
ws:SetAttribute("BunchAt", roblox.Vector3.new(400, 134.46, 1400))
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
local holder = roblox.Instance.new("Folder") holder.Name = "DefensePkg"
local module = roblox.Instance.new("ModuleScript") module.Name = "Main" module.Source = source module.Parent = holder
file.Jobs:Clone().Parent = holder
holder.Parent = server
fs.writeFile(out, roblox.serializePlace(place)) print("wrote", out)

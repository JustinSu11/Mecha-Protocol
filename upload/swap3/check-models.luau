-- Read-only check of every part model, for the place that friends will play. It changes nothing that stays.
-- Run it in a Play test (never in the public game), first on the SERVER and then on a CLIENT. Each run prints one block.
-- LOAD = true also asks Roblox for every mesh, on the client only. That takes memory: leave it off below 8 GB free.
local LOAD = false
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ContentProvider = game:GetService("ContentProvider")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local Scenes = require(Shared:WaitForChild("ShowpieceScenes"))
local models = ReplicatedStorage:WaitForChild("PartModels")

local out: { string } = {}
local function say(title: string, list: { string })
	table.sort(list)
	table.insert(out, `{if #list == 0 then "ok  " else "LOOK"} {title}: {#list}{if #list > 0 then " | " .. table.concat(list, ", ") else ""}`)
end

-- 1. The models themselves.
local seen: { [string]: number } = {}
local noMiddle: { string }, twice: { string }, badMesh: { string } = {}, {}, {}
local meshes: { MeshPart } = {}
for _, model in models:GetChildren() do
	seen[model.Name] = (seen[model.Name] or 0) + 1
	if seen[model.Name] == 2 then
		table.insert(twice, model.Name)
	end
	if model:IsA("Model") then
		if not model.PrimaryPart then
			table.insert(noMiddle, model.Name)
		end
		for _, item in model:GetDescendants() do
			if item:IsA("MeshPart") then
				table.insert(meshes, item)
				if item.MeshId == "" or math.min(item.Size.X, item.Size.Y, item.Size.Z) <= 0.001 then
					table.insert(badMesh, `{model.Name}.{item.Name}`)
				end
			end
		end
	end
end
say("models without a middle (the mech or the builder would fail)", noMiddle)
say("two models with the same name", twice)
say("meshes without an ID or a size", badMesh)

-- 2. Every part gets made once, the way the game makes it.
local fails: { string }, plain: { string }, sizes: { string } = {}, {}, {}
for id, part in Parts.list do
	local ok, made = pcall(PartBlock.create, id, 1, CFrame.identity, nil, nil)
	if not ok then
		table.insert(fails, `{id} ({made})`)
		continue
	end
	local block = made :: BasePart
	if Grades.parts[Parts.jobs[id]] and not PartBlock.hasModel(id) then
		table.insert(plain, id)
	end
	local skin = block:FindFirstChild("Skin")
	if skin and skin:IsA("Model") and part.kind ~= "Structure" then
		local _, box = skin:GetBoundingBox()
		local most = math.max(box.X / part.size[1], box.Y / part.size[2], box.Z / part.size[3])
		local tall = math.max(box.X, box.Y, box.Z) / math.max(part.size[1], part.size[2], part.size[3])
		if most > 1.6 or tall < 0.5 then
			table.insert(sizes, `{id} {string.format("%.1f", most)}x`)
		end
	end
	block:Destroy()
end
say("parts that fail to build", fails)
say("parts that show as a plain block", plain)
say("models much bigger or smaller than their part", sizes)

-- 3. Full models: only from grade 7 up, and each with its plain one.
local low: { string }, alone: { string }, waiting: { string }, full = {}, {}, {}, 0
for name in seen do
	local id = string.match(name, "^(.+)Full$")
	local part = id and Parts.list[id]
	if id and part then
		full += 1
		if part.grade < 7 then
			table.insert(low, name)
		end
		if not seen[id] then
			table.insert(alone, name)
		end
	end
end
say("full models below grade 7 (would play an effect)", low)
say("full models without their plain one", alone)

-- 4. The pieces that each effect moves.
local lost: { string } = {}
for id, scene in Scenes do
	if not seen[id .. "Full"] then
		table.insert(waiting, id)
		continue
	end
	local bones: { [string]: boolean } = {}
	for _, name in { id, id .. "Full" } do
		local model = models:FindFirstChild(name)
		local names: { [string]: boolean } = {}
		for _, item in if model then model:GetDescendants() else {} do
			if item:IsA("Bone") then
				bones[item.Name] = true
			else
				names[item.Name] = true
			end
		end
		for piece in if scene.plain then scene.meshes or {} else {} do
			if not names[piece] then
				table.insert(lost, `{name}:{piece}`)
			end
		end
	end
	if not scene.plain and not scene.meshes then
		-- A bone that only carries an extra model, such as the rocks around the black hole, isn't in the part's own model.
		local carries: { [string]: boolean } = {}
		for _, prop in scene.props or {} do
			if prop.on then
				carries[prop.on] = true
			end
		end
		for name in scene.bones do
			if not bones[name] and not carries[name] then
				table.insert(lost, `{id}:bone {name}`)
			end
		end
	end
	for _, prop in scene.props or {} do
		if not seen[prop.model] then
			table.insert(lost, `{id}:model {prop.model}`)
		end
	end
	if scene.ground and not seen[scene.ground.model] then
		table.insert(lost, `{id}:model {scene.ground.model}`)
	end
end
say("effects that miss a piece of their model", lost)
say("effects that wait for their full model", waiting)

-- 5. Whether Roblox hands out each mesh.
if LOAD and RunService:IsClient() then
	local byId: { [string]: string } = {}
	for _, mesh in meshes do
		local model = mesh:FindFirstAncestorWhichIsA("Model")
		byId[mesh.MeshId] = `{if model then model.Name else "?"}.{mesh.Name}`
	end
	local bad: { string }, asked, answered = {}, 0, 0
	for at = 1, #meshes, 40 do
		local some = table.move(meshes, at, math.min(at + 39, #meshes), 1, {})
		asked += #some
		ContentProvider:PreloadAsync(some, function(content: string, status: Enum.AssetFetchStatus)
			answered += 1
			if status ~= Enum.AssetFetchStatus.Success then
				table.insert(bad, `{byId[content] or content} {status.Name}`)
			end
		end)
	end
	table.insert(out, `asked for {asked} meshes, {answered} answers`)
	say("meshes that Roblox doesn't hand out", bad)
end

local held = workspace:GetAttribute("HeldParts")
local count = 0
if typeof(held) == "string" then
	for _ in string.gmatch(held, "[^,]+") do
		count += 1
	end
end
table.insert(
	out,
	`{#models:GetChildren()} models, {full} full, {#meshes} meshes. Switch HoldPartsWithoutModel = {tostring(workspace:GetAttribute("HoldPartsWithoutModel"))}, held parts: {count}`
)
local side = if RunService:IsServer() then "SERVER" else "CLIENT"
print(`== check-models on the {side} ==\n{table.concat(out, "\n")}`)

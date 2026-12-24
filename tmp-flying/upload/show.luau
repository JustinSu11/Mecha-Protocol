-- Test only. Run on the SERVER in a private Play test of the saved shared place. It shows the new models without the game's
-- code: the game on dev doesn't know these parts yet. Each group is a plate with a cube, a rotor on top, the right wing on
-- its right (+X) and the Left model on its left, placed the way the game's turns come out. Back row: the Full models.
local models = game:GetService("ReplicatedStorage").PartModels
local RunService = game:GetService("RunService")
local GRADES = { "Riot", "Warlord", "Forbidden" }
local BASE = Vector3.new(0, 3000, 0)
local folder = Instance.new("Folder")
folder.Name, folder.Parent = "FlyShow", workspace
local fans: { MeshPart } = {}

local function block(size: Vector3, at: Vector3, color: Color3)
	local part = Instance.new("Part")
	part.Anchored, part.Size, part.Position, part.Color, part.Parent = true, size, at, color, folder
end

local function show(name: string, at: Vector3)
	local found = models:FindFirstChild(name)
	if not found then
		warn(`FLYSHOW missing {name}`)
		return
	end
	local model = found:Clone()
	model:PivotTo(CFrame.new(at))
	model.Parent = folder
	for _, item in model:GetDescendants() do
		if item:IsA("MeshPart") and item:GetAttribute("Fan") == true then
			for _, weld in item:GetChildren() do
				if weld:IsA("WeldConstraint") then
					weld:Destroy()
				end
			end
			table.insert(fans, item)
		end
	end
	print(`FLYSHOW {name}`)
end

block(Vector3.new(600, 2, 320), BASE + Vector3.new(0, -32, 60), Color3.fromRGB(150, 150, 150))
for number, grade in GRADES do
	-- From the front, the first group is on the right of the picture.
	local middle = BASE + Vector3.new((number - 2) * 190, 0, 0)
	for row, ending in { "", "Full" } do
		if ending == "Full" and number == 1 then
			continue
		end
		local at = middle + Vector3.new(0, 0, (row - 1) * 130)
		block(Vector3.new(20, 20, 20), at, Color3.fromRGB(90, 90, 100))
		show(`{grade}Wing{ending}`, at + Vector3.new(40, 0, 0))
		show(`{grade}WingLeft{ending}`, at + Vector3.new(-40, 0, 0))
		show(`{grade}Rotor{ending}`, at + Vector3.new(0, 20, 0))
	end
end

local turned = 0
RunService.Heartbeat:Connect(function(step)
	-- The game's slow speed: 6 radians a second.
	turned += step * 6
	for _, fan in fans do
		fan.CFrame = CFrame.new(fan.Position) * CFrame.Angles(0, turned, 0)
	end
end)
print(`FLYSHOW done, {#fans} fans turn`)

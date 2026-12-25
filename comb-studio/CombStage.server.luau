--!strict
-- For a local copy only. Three mechs that stand still high above the map, for the stills of CombTest.
local Server = game:GetService("ServerScriptService"):WaitForChild("Server") :: any
local BotBuilds = require(Server:WaitForChild("BotBuilds")) :: any
local MechAssembly = require(Server:WaitForChild("MechAssembly")) :: any
local MechHealth = require(Server:WaitForChild("MechHealth")) :: any
local mechs = workspace:WaitForChild("Mechs", math.huge) :: Instance
local STAGE = CFrame.new(0, 4000, 14000)

-- As big as a mech may be: 33 cubes each way.
local function cross(): { any }
	local build: { any } = { { id = "JunkFrame", cell = { x = -1, y = 0, z = -1 }, face = 1, grid = 10 } }
	local function frame(x: number, y: number, z: number)
		table.insert(build, { id = "JunkFrame", cell = { x = x, y = y, z = z }, face = 1 })
	end
	for step = 1, 7 do
		for _, side in { 1, -1 } do
			frame(-1 + 2 * step * side, 0, -1)
			frame(-1, 0, -1 + 2 * step * side)
		end
	end
	for step = 1, 12 do
		frame(-1, 2 * step, -1)
	end
	for _, x in { -5, 4, -9, 8, -13, 12 } do
		table.insert(build, { id = "JunkLeg", cell = { x = x, y = -1, z = -1 }, face = 2 })
	end
	table.insert(build, { id = "JunkCannon", cell = { x = 15, y = 0, z = -1 }, face = 4 })
	table.insert(build, { id = "JunkCannon", cell = { x = -16, y = 0, z = -1 }, face = 3 })
	return build
end

local spots = {
	CombLeft = { build = BotBuilds.painted(BotBuilds.list[1], BotBuilds.COATS[1]), at = Vector3.new(-95, 0, 0) },
	CombRight = { build = BotBuilds.painted(BotBuilds.list[3], BotBuilds.COATS[2]), at = Vector3.new(95, 0, 0) },
	CombBig = { build = cross(), at = Vector3.new(0, 0, 3000) },
}
for name, spot in spots do
	-- They face the camera, a little to the side.
	local turned = CFrame.Angles(0, math.pi + 0.5, 0)
	local mech = MechAssembly.create(spot.build, STAGE * CFrame.new(spot.at) * turned)
	mech.Name = name
	mech:SetAttribute("Armed", true)
	MechHealth.add(mech, spot.build, function() end)
	mech.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	local root = assert(mech.PrimaryPart, "no root")
	root.Anchored = true
	mech.Parent = mechs
end
print("COMB stage ready")

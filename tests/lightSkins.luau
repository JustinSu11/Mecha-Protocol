-- Simplifying the mechs far away comes to an end. It takes at most 8 ms of a frame, so if it never ends, every frame is
-- 8 ms longer and 32 mechs can't run at 60 frames per second.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local LightSkin = require("../src/shared/LightSkin")
local Parts = require("../src/shared/Parts")

local Instance, Vector3, CFrame, Enum = roblox.Instance, roblox.Vector3, roblox.CFrame, roblox.Enum
local BLOCKS, ROUNDS = 100, 60

local mechs, mech, root = Instance.new("Folder"), Instance.new("Model"), Instance.new("Part")
mech.Name = "Extra1"
root.Name = "Root"
root.Position = Vector3.new(0, 0, 1000)
root.Parent = mech
mech.PrimaryPart = root
mech.Parent = mechs
for at = 1, BLOCKS do
	local block = Instance.new("Part")
	block.Name = "JunkSlope"
	block.Parent = mech
	-- Every fourth has a model on it, and the mesh of the others is the block itself.
	if at % 4 == 0 then
		local skin = Instance.new("Model")
		skin.Name = "Skin"
		Instance.new("Part").Parent = skin
		skin.Parent = block
	end
end

-- Every look at the clock takes 1 ms, so a frame has time for a few blocks.
local now = 0
local waits: { number } = {}
local shared = { LightSkin = LightSkin, Parts = Parts }
local environment = {
	game = {
		GetService = function(_: any, name: string): any
			return if name == "Players"
				then { LocalPlayer = { UserId = 1 } }
				else {
					WaitForChild = function()
						return {
							WaitForChild = function(_: any, module: string)
								return module
							end,
						}
					end,
				}
		end,
	},
	require = function(module: string): any
		return shared[module]
	end,
	workspace = {
		CurrentCamera = { CFrame = CFrame.new() },
		WaitForChild = function()
			return mechs
		end,
	},
	os = {
		clock = function(): number
			now += 0.001
			return now
		end,
	},
	task = {
		wait = function(seconds: number)
			table.insert(waits, seconds)
			if #waits > ROUNDS then
				error("enough")
			end
		end,
	},
	Vector3 = Vector3,
	CFrame = CFrame,
	Enum = Enum,
}
local LightSkins = luau.load(fs.readFile("src/client/LightSkins.luau"), {
	debugName = "LightSkins",
	environment = setmetatable(environment, { __index = getfenv() }),
})()
local _, problem = pcall(LightSkins.start)
assert(string.find(tostring(problem), "enough", 1, true), tostring(problem))
assert(waits[2] == 0, "It spreads the work over frames")
assert(waits[ROUNDS] > 0, "It never finishes, so it takes time from every frame")
print("ok: simplifying distant mechs comes to an end")

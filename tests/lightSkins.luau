-- Simplifying the mechs far away comes to an end, and from then on costs nothing. It takes at most 8 ms of a frame, so
-- if it never ends, 32 mechs can't run at 60 frames per second.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local LegSkin = require("../src/shared/LegSkin")
local LightSkin = require("../src/shared/LightSkin")
local Parts = require("../src/shared/Parts")

local Instance, Vector3, CFrame, Enum = roblox.Instance, roblox.Vector3, roblox.CFrame, roblox.Enum
local BLOCKS, PIECES, ROUNDS = 100, 12, 60

local added: { () -> () } = {}
roblox.implementProperty("Model", "DescendantAdded", function()
	return {
		Connect = function(_: any, listener: () -> ())
			table.insert(added, listener)
			return { Disconnect = function() end }
		end,
	}
end)
roblox.implementMethod("Model", "GetScale", function()
	return 1
end)

local mechs, mech, root = Instance.new("Folder"), Instance.new("Model"), Instance.new("Part")
mech.Name = "Extra1"
root.Name = "Root"
root.Position = Vector3.new(0, 0, 1000)
root.Parent = mech
mech.PrimaryPart = root
mech.Parent = mechs

local function addBlock(hasModel: boolean): any
	local block = Instance.new("Part")
	block.Name = "JunkSlope"
	if hasModel then
		local skin = Instance.new("Model")
		skin.Name = "Skin"
		for size = 1, PIECES do
			local piece = Instance.new("Part")
			piece.Size = Vector3.one * size
			piece.CFrame = CFrame.new()
			piece.Parent = skin
		end
		skin.Parent = block
	end
	block.CFrame = CFrame.new()
	block.Parent = mech
	return block
end
-- Every fourth has a model on it, and the mesh of the others is the block itself.
local first
for at = 1, BLOCKS do
	local block = addBlock(at % 4 == 0)
	first = first or (if at % 4 == 0 then block else nil)
end
-- A spider leg that stands on a claw among its fine pieces.
local leg = addBlock(true)
leg.Name = "JunkArchSpiderLeg"
local fine = Instance.new("Folder")
fine.Name = "Detail"
fine.Parent = leg.Skin
local function foot(name: string, bottom: number, parent: any)
	local piece, weld = Instance.new("Part"), Instance.new("Weld")
	piece.Name, piece.Size = name, Vector3.new(4, 10, 4)
	weld.Name, weld.C0 = "Hold", CFrame.new(12, bottom + 5, 0)
	weld.Parent = piece
	piece.Parent = parent
end
foot("Body_Primary.Foot", -15.2, leg.Skin)
foot("Body_Detail.Foot", -20, fine)
foot("Body_Detail.Shin", -21, fine)
local function piecesOf(block: any): number
	return #block.Skin:GetChildren()
end

-- Every look at the clock takes 1 ms, so a frame has time for a few blocks.
local now, looks = 0, 0
local waits: { number } = {}
local late: any = nil
local shared = {
	LegSkin = LegSkin,
	LightSkin = LightSkin,
	Parts = {
		list = setmetatable({}, {
			__index = function(_: any, id: string): any
				looks += 1
				return Parts.list[id]
			end,
		}),
	},
}
local looksWhenDone = 0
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
			if #waits == ROUNDS then
				looksWhenDone = looks
			elseif #waits == 2 * ROUNDS then
				assert(looks == looksWhenDone, "It keeps looking through a mech that is done")
				-- A repaired part comes back with its model.
				late = addBlock(true)
				for _, listener in added do
					listener()
				end
			elseif #waits > 3 * ROUNDS then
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
assert(piecesOf(first) < PIECES, "A distant part kept all its pieces")
assert(piecesOf(late) == piecesOf(first), "A part that came later kept all its pieces")
assert(fine:FindFirstChild("Body_Detail.Foot"), "A distant leg hangs in the air without the claw it stands on")
assert(not fine:FindFirstChild("Body_Detail.Shin"), "A distant leg kept its bolts")
print("ok: simplifying distant mechs comes to an end, and then costs nothing")

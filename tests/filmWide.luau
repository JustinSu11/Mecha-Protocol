-- The copies of a film that keep their light (docs/DESIGN.md, the films of the crates) stand exactly where the yard's own pieces do, and
-- never both at once. After the film the yard is as it was.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Instance, CFrame, Vector3 = roblox.Instance, roblox.CFrame, roblox.Vector3

local function piece(name: string, at: any): any
	local parts =
		{ Name = name, CFrame = CFrame.new(at), Position = at, LocalTransparencyModifier = 0, Color = 1, Material = 2 }
	parts.IsA = function(_, class: string)
		return class == "BasePart" or class == "MeshPart"
	end
	parts.GetChildren = function()
		return {}
	end
	parts.Clone = function()
		return piece(name, at)
	end
	-- What shines on it.
	parts.skin = { EmissiveStrength = 3 }
	parts.FindFirstChildOfClass = function()
		return parts.skin
	end
	return parts
end
local near, gone = Vector3.new(0, 200, 560), Vector3.new(0, 200, -5800)
local gate, across = piece("YardGate", near), piece("YardGate", gone)
local ground, sign, mark = piece("YardGroundA", near), piece("YardFar3", near), piece("Mark3", near)
local pieces = { gate, across, ground, sign, mark }
local look = {
	GetChildren = function()
		return pieces
	end,
	FindFirstChild = function(_, name: string): any
		for _, one in pieces do
			if one.Name == name then
				return one
			end
		end
		return nil
	end,
}
local function holds(child: any): any
	return {
		FindFirstChild = function()
			return child
		end,
	}
end

local shown: { [any]: boolean } = {}
local copies: { any } = {}
local modules: { [string]: any } = {
	FilmKit = {
		group = function(_, name: string): any
			return { Name = name }
		end,
		show = function(_, group: any, isShown: boolean)
			shown[group] = isShown
		end,
	},
	KingpinShots = { WIDE = { yard = { "YardGate" }, out = { "YardGroundA" } } },
}
local FilmWide = luau.load(fs.readFile("src/client/FilmWide.luau"), {
	environment = setmetatable({
		CFrame = CFrame,
		Vector3 = Vector3,
		Instance = Instance,
		workspace = holds(holds(holds(look))),
		script = {
			Parent = {
				WaitForChild = function(_, name: string): string
					return name
				end,
			},
		},
		require = function(name: string): any
			return modules[name]
		end,
	}, { __index = getfenv() }),
})()
local stage = {
	undo = {},
	kit = {
		mesh = function(name: string): any
			local copy = piece(name, Vector3.new(0, 0, 0))
			table.insert(copies, copy)
			return copy
		end,
	},
}
local wide = FilmWide.new(stage, CFrame.new(0, 0, 0))
assert(#copies == 2 and copies[1].CFrame == gate.CFrame, "not a copy each of the gate and the ground, where they stand")
for _, copy in copies do
	assert(copy.Name == "YardGateWide" or copy.Name == "YardGroundAWide", copy.Name)
	assert(copy.Anchored and copy.CanCollide == false, "a copy falls or is in the way")
end

local function state(name: string, wanted: { number })
	for i, one in { gate, across, ground, sign, mark } do
		assert(
			one.LocalTransparencyModifier == wanted[i],
			`{name}: {one.Name} {i} is at {one.LocalTransparencyModifier}`
		)
	end
	for group, isShown in shown do
		local own = if group.Name == "Wide-yard" then gate else ground
		assert(isShown == (own.LocalTransparencyModifier == 1), `{name}: {group.Name} and the yard's own piece`)
	end
end
wide.enter({ place = "sky" })
state("the fall", { 1, 0, 0, 0, 0 })
wide.enter({ place = "yard" })
state("the yard", { 1, 0, 0, 0, 0 })
-- The black hole takes the light of the lamps around it, and only theirs.
local function shines(wanted: { [string]: number })
	for _, copy in copies do
		assert(copy.skin.EmissiveStrength == wanted[copy.Name], `{copy.Name} shines at {copy.skin.EmissiveStrength}`)
	end
end
wide.dim(0.5)
shines({ YardGateWide = 1.5, YardGroundAWide = 3 })
wide.dim(1)
shines({ YardGateWide = 3, YardGroundAWide = 3 })
wide.enter({ place = "void" })
wide.enter({ place = "out" })
state("the letters", { 0, 0, 1, 1, 0 })
for i = #stage.undo, 1, -1 do
	stage.undo[i]()
end
state("after the film", { 0, 0, 0, 0, 0 })
print("ok: the pieces that keep their light in a film stand in for the yard's own")

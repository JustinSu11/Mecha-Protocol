--!strict
-- Mechs are the giants of the arena. Justin on 2026-12-24: what people built "should feel like it would be crushed by our
-- mechs". So a mech that walks through a town flattens the houses it steps on and knocks thin towers over, away from itself.
-- What it doesn't touch stays, and so does everything under a mech that flies over the roofs.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local Rules = luau.load(fs.readFile("src/shared/SmallThings.luau"), {
	debugName = "SmallThings",
	environment = setmetatable({ CFrame = CFrame, Vector3 = Vector3 }, { __index = getfenv() }),
})()

-- A wreck stands at (1000, 50, -400), turned by a quarter. A house is 34 studs wide and 29 high, a lamp 27 high.
local WRECK: any = CFrame.new(1000, 50, -400) * CFrame.Angles(0, math.pi / 2, 0)
local HOUSE, LAMP = 29, 27
local function thing(x: number, z: number, more: any?): any
	local entry = { piece = "house", paint = "red", at = { x, 0, z, 1, 0, 0, 0, 1, 0, 0, 0, 1 } }
	for key, value in more or {} do
		(entry :: any)[key] = value
	end
	return Rules.read(entry, WRECK)
end
local house = thing(100, 0)
assert((house.at.Position - Vector3.new(1000, 50, -500)).Magnitude < 0.01, "A house turns with its wreck")
assert(Rules.stands(house), "A house stands until a mech comes")
local crushed = table.clone(house)
crushed.piece = "house_crushed"
assert(not Rules.stands(crushed), "A house with the print of a foot in it isn't stamped flat a second time")

-- A mech of normal size: 100 studs high and 60 wide. Its middle is 50 studs over the ground that it stands on.
local SIZE: any = Vector3.new(60, 100, 60)
local function under(what: any, tall: number, x: number, z: number, up: number): boolean
	return Rules.isUnder(what, tall, CFrame.new(x, 100 + up, z), SIZE, 50 + up)
end
assert(under(house, HOUSE, 1000, -500, 0), "It crushes the house it stands on")
assert(under(house, HOUSE, 1015, -510, 0), "One foot is enough")
assert(not under(house, HOUSE, 1000, -400, 0), "A house 100 studs away stays")
assert(not under(house, HOUSE, 1000, -500, 40), "A mech that flies over the roof leaves the house alone")
assert(under(house, HOUSE, 1000, -500, 15), "A mech that flies lower than the roof doesn't")

-- The mech looks for things in the squares around it, so what it stands on has to be in one of them.
for _, at in { Vector3.new(999, 0, -501), Vector3.new(1001, 0, -499), Vector3.new(-1, 0, 1), Vector3.new(-250, 0, 777) } do
	for _, off in { Vector3.zero, Vector3.new(22, 0, -22), Vector3.new(-22, 0, 22) } do
		local found = false
		for _, cell in Rules.cells(CFrame.new(at + off), SIZE) do
			found = found or cell == Rules.cell(at)
		end
		assert(found, `A mech at {at + off} finds what stands at {at}`)
	end
end

-- The house: flat on the ground, where it was.
local at, scale = Rules.broken(house, false, Vector3.new(1000, 100, -490), 1)
assert(scale.Y * HOUSE < HOUSE / 5, "A crushed house is flat")
assert(scale.X >= 1 and scale.Z >= 1, "It bursts outward, not inward")
assert((at.Position - house.at.Position).Magnitude < 0.01 and at.UpVector.Y > 0.99, "It stays on the ground")
at, scale = Rules.broken(house, false, Vector3.new(1000, 100, -490), 0)
assert(scale == Vector3.one, "It starts whole")

-- The lamp: it falls away from the mech and lies there in its full length.
for _, way in { Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, Vector3.new(0.6, 0, -0.8) } do
	at, scale = Rules.broken(house, true, house.at.Position - way * 25 + Vector3.yAxis * 50, 1)
	assert(scale == Vector3.one, "A lamp isn't squeezed")
	local top = (at * CFrame.new(0, LAMP, 0)).Position - house.at.Position
	assert(top:Dot(way) > LAMP * 0.95, "Its top falls away from the mech")
	assert(top.Y > 0 and top.Y < LAMP / 5, "It lies on the ground, not in it")
end

-- What was flat or lay on its side before the match breaks no second time.
assert(not Rules.stands(thing(0, 0, { scale = { 1.12, 0.13, 1.12 } })), "A house that is flat already stays as it is")
assert(
	not Rules.stands(thing(0, 0, { at = { 0, 0, 0, 1, 0, 0, 0, 0, -1, 0, 1, 0 } })),
	"So does a crane that lies down"
)
print("ok: mechs crush the small things they step on and leave the others standing")

-- Showpiece parts look right on any side of a mech: Justin asked for that on 2026-12-22 ("no hat pieces"). And every mech carries
-- a light model, with the full one over it up close, so that 32 mechs can stay at 60 frames per second.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Instance, Vector3 = roblox.CFrame, roblox.Instance, roblox.Vector3
local Color3 = roblox.Color3
roblox.implementMethod("Model", "PivotTo", function(model, to)
	local from = model.PrimaryPart.CFrame
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") then
			item.CFrame = to * from:ToObjectSpace(item.CFrame)
		end
	end
end)

local ID = "ForbiddenEmp2"
local isClient = false
local models = Instance.new("Folder")
local loaded: { [string]: any } = {}
local shared = {}
function shared.WaitForChild(_, name: string)
	return `./{name}`
end
local services = {
	ReplicatedStorage = {
		FindFirstChild = function()
			return models
		end,
		WaitForChild = function()
			return shared
		end,
	},
	RunService = {
		IsClient = function()
			return isClient
		end,
	},
}
local function load(path: string): any
	if loaded[path] == nil then
		local environment = {
			game = {
				GetService = function(_, name)
					return services[name]
				end,
			},
			require = function(module: string)
				return load(`src/shared/{string.sub(module, 3)}`)
			end,
		}
		for _, name in { "CFrame", "Vector3", "Color3", "Enum", "Instance" } do
			environment[name] = roblox[name]
		end
		loaded[path] = luau.load(fs.readFile(`{path}.luau`), {
			debugName = path,
			environment = setmetatable(environment, { __index = getfenv() }),
		})()
	end
	return loaded[path]
end
local PartBlock, Upright, FullSkin =
	load("src/shared/PartBlock"), load("src/shared/Upright"), load("src/client/FullSkin")
local Paint = load("src/shared/Paint")

local ROCK, HEAD, FOOT = Vector3.new(2, -1, 3), Vector3.new(0, 5, -4), Vector3.new(0, -6, 0)
local function modelOf(name: string, pieces: { { name: string, channel: string, at: any, bones: { [string]: any }? } })
	local model, root = Instance.new("Model"), Instance.new("Part")
	model.Name, root.Name, root.CFrame = name, "Root", CFrame.new()
	root.Parent = model
	model.PrimaryPart = root
	for _, piece in pieces do
		local folder = model:FindFirstChild(piece.channel) or Instance.new("Folder")
		folder.Name, folder.Parent = piece.channel, model
		local part = Instance.new("MeshPart")
		part.Name, part.CFrame, part.Parent = piece.name, CFrame.new(piece.at), folder
		part.Color = Color3.fromRGB(1, 2, 3)
		part:SetAttribute("Fork", string.match(piece.name, "Fork$") ~= nil)
		-- The model comes welded together.
		local weld = Instance.new("Weld")
		weld.Part0, weld.Part1, weld.Parent = root, part, part
		if string.match(piece.name, "Scene$") then
			part:SetAttribute("InScene", true)
		end
		for bone, at in piece.bones or {} do
			local made = Instance.new("Bone")
			made.Name, made.CFrame, made.Parent = bone, CFrame.new(at - piece.at), part
		end
	end
	model.Parent = models
end
modelOf(ID, {
	{ name = "Body_Primary", channel = "Primary", at = FOOT },
	{ name = "Body_Primary.Scene", channel = "Primary", at = HEAD },
	{ name = "Body_Hardware.Scene", channel = "Hardware", at = ROCK },
})
modelOf(`{ID}Full`, {
	{ name = "Body_Primary", channel = "Primary", at = Vector3.new(1, 1, 1), bones = { Root = FOOT, Head = HEAD } },
	{ name = "Body_Hardware", channel = "Hardware", at = Vector3.new(0, 2, 0), bones = { Rock = ROCK } },
})

local function isAt(a, b): boolean
	return (a - b).Magnitude < 1e-3
end
local function piece(skin, channel: string, name: string)
	return skin:FindFirstChild(channel):FindFirstChild(`Body_{name}`)
end
local function boneAt(skin, channel: string, name: string)
	local mesh = piece(skin, channel, channel)
	return mesh.CFrame * mesh:FindFirstChild(name).CFrame
end

-- Every way that a player can turn a part.
local middle, sides = Vector3.new(30, 60, -20), { Vector3.xAxis, Vector3.yAxis, Vector3.zAxis }
local tried = 0
for _, axis in sides do
	for _, out in { axis, -axis } do
		for _, other in sides do
			for _, back in if other == axis then {} else { other, -other } do
				tried += 1
				local frame = CFrame.fromMatrix(middle, out:Cross(back), out, back)
				local where = `The dragon on the side toward {out}, turned toward {back},`
				isClient = false
				local block = PartBlock.create(ID, 1, frame)
				local skin = block.Skin
				local scene = block:GetAttribute("Scene") or CFrame.new()
				local world = frame * scene
				assert(world.UpVector.Y > 0.999, `{where} doesn't stand upright`)
				-- The foot holds on to the side that the part is on, and the rest turns as one.
				assert(isAt(piece(skin, "Primary", "Primary").CFrame.Position, frame * FOOT), `{where} lost its foot`)
				assert(
					isAt(piece(skin, "Primary", "Primary.Scene").CFrame.Position, world * HEAD),
					`{where} lost its head`
				)
				assert(
					isAt(piece(skin, "Hardware", "Hardware.Scene").CFrame.Position, world * ROCK),
					`{where} lost a rock`
				)
				if math.abs(out.Y) < 0.5 then
					assert(world.LookVector:Dot(out) > 0.9, `{where} looks at the mech`)
				else
					assert(world.LookVector:Dot(-back) > 0.99, `{where} doesn't look to the front of its part`)
				end
				-- The full model is in the same places, whoever puts it there.
				local cover = FullSkin.put(block, skin)
				assert(cover, "The full model is in the place, but doesn't show")
				isClient = true
				for _, full in { cover.skin, PartBlock.create(ID, 1, frame).Skin } do
					assert(isAt(boneAt(full, "Primary", "Root").Position, frame * FOOT), `{where} lost its full foot`)
					assert(isAt(boneAt(full, "Primary", "Head").Position, world * HEAD), `{where} lost its full head`)
					assert(isAt(boneAt(full, "Hardware", "Rock").Position, world * ROCK), `{where} lost a full rock`)
					assert(boneAt(full, "Primary", "Head").UpVector.Y > 0.999, `{where} has a crooked head`)
				end
			end
		end
	end
end
assert(tried == 24, `{tried} ways to turn a part`)

-- Something that grows out of its foot stays on it, and only turns so that its back is up on a wall.
Upright.WAYS.ForbiddenBlink2 = "Spin"
for _, out in { Vector3.xAxis, -Vector3.zAxis } do
	for _, back in { Vector3.yAxis, -Vector3.yAxis } do
		local frame = CFrame.fromMatrix(middle, out:Cross(back), out, back)
		local turned = frame * (Upright.of("ForbiddenBlink2", frame) or CFrame.new())
		assert(turned.UpVector:Dot(out) > 0.999, "It came off its foot")
		assert(turned.LookVector.Y < -0.999, "Its back isn't up")
	end
end
assert(Upright.of("ForbiddenBlink2", CFrame.new()) == nil, "It turns on top, where the player already chose")
assert(Upright.of("JunkCannon", CFrame.Angles(math.pi / 2, 0, 0)) == nil, "Other parts are left alone")

-- Up close the full model has the paint of the light one, and covers it. Afterward everything is as before.
isClient = false
local block = PartBlock.create(ID, 1, CFrame.new(), { 3, 0, 0, 0 }, 2)
local rgb, light = Paint.palette[3].rgb, piece(block.Skin, "Primary", "Primary.Scene")
local root = block.Skin.PrimaryPart
root.Transparency = 1
assert(not block.Skin:FindFirstChildWhichIsA("Bone", true), "Every mech carries the model with bones")
local cover = FullSkin.put(block, block.Skin)
local body = piece(cover.skin, "Primary", "Primary")
assert(
	math.abs(body.Color.R * 255 - rgb[1]) < 1 and body.Material == light.Material,
	"The full model has another paint"
)
assert(light.Transparency == 1 and body.Transparency == 0, "Both models show")
assert(not body.CanQuery and not body.CanCollide and body.Massless and not body.Anchored, "Only the block gets hit")
FullSkin.take(cover)
assert(light.Transparency == 0 and root.Transparency == 1, "The light model doesn't come back as it was")
assert(not block:FindFirstChild("FullSkin"), "The full model stays")
local whole = models:FindFirstChild(`{ID}Full`)
local whatHolds = whole.PrimaryPart
whole.PrimaryPart = nil
assert(not FullSkin.has(ID) and FullSkin.put(block, block.Skin) == nil, "A model without its middle counts as there")
whole.PrimaryPart = whatHolds
whole:Destroy()
assert(
	not FullSkin.has(ID) and FullSkin.put(block, block.Skin) == nil and light.Transparency == 0,
	"A place without it"
)

-- A wheel turns its whole model (src/client/Walk.luau). What holds it stays still, in the light model and in the full one.
local WHEEL, ARM = "ForbiddenWheel2", Vector3.new(-4, 5, 1)
for _, name in { WHEEL, `{WHEEL}Full` } do
	modelOf(name, {
		{ name = "Body_Primary", channel = "Primary", at = Vector3.new(0, 0, 0) },
		{ name = "Body_Hardware.Fork", channel = "Hardware", at = ARM },
	})
end
local at = CFrame.new(5, 6, 7) * CFrame.Angles(0, 1, 0)
local wheel = PartBlock.create(WHEEL, 1, at)
-- Up close while it has rolled a bit already.
local axle = wheel.Skin.PrimaryPart
axle.CFrame = at * CFrame.Angles(2, 0, 0)
local close = assert(FullSkin.put(wheel, wheel.Skin), "The full wheel doesn't show")
for _, model in { wheel.Skin, close.skin } do
	local arm, tire = piece(model, "Hardware", "Hardware.Fork"), piece(model, "Primary", "Primary")
	local joints = {}
	for _, item in arm:GetChildren() do
		if item:IsA("Weld") then
			table.insert(joints, item)
		end
	end
	assert(#joints == 1 and joints[1].Part0 == wheel, "What holds the wheel rolls along")
	assert(isAt((wheel.CFrame * joints[1].C0).Position, at * ARM), "What holds the wheel is in the wrong place")
	assert(tire:FindFirstChildWhichIsA("Weld").Part0 == model.PrimaryPart, "The tire doesn't roll")
end

-- A part without bones gets finer meshes over its own. They follow it when it turns, wear its paint, and leave nothing behind.
local GUN = "GodCannon"
modelOf(GUN, {
	{ name = "Body_Primary", channel = "Primary", at = HEAD },
	{ name = "Body_Accent.Knee", channel = "Accent", at = ROCK },
})
isClient = false
local bare = PartBlock.create(GUN, 1, at)
local nothing = FullSkin.lay(bare, bare.Skin)
assert(#nothing.over == 0 and piece(bare.Skin, "Primary", "Primary").Transparency == 0, "A place without it")
-- The middle of a finer mesh can be somewhere else.
local MOVED = Vector3.new(0.1, 0.2, 0)
modelOf(`{GUN}Full`, {
	{ name = "Body_Primary", channel = "Primary", at = HEAD + MOVED },
	{ name = "Body_Accent.Knee", channel = "Accent", at = ROCK },
})
local gun = PartBlock.create(GUN, 1, at, { 3, 0, 0, 0 }, 2)
local plain = piece(gun.Skin, "Primary", "Primary")
local before = #gun:GetDescendants()
local turned = plain.CFrame * CFrame.Angles(0.4, 0, 0)
plain.CFrame = turned
local laid = FullSkin.lay(gun, gun.Skin)
assert(
	#laid.over == 2 and laid.skin == gun.Skin and plain.Transparency == 1,
	"The finer meshes don't cover the plain ones"
)
for _, fine in laid.over do
	local joint = fine:FindFirstChildWhichIsA("Weld")
	assert(#fine:GetChildren() == 1 and joint.Part1 == fine, "A finer mesh hangs on something else too")
	assert(
		fine.Transparency == 0 and not fine.CanQuery and fine.Massless and not fine.Anchored,
		"Only the block gets hit"
	)
	if joint.Part0 == plain then
		assert(isAt(fine.CFrame.Position, turned * MOVED), "The finer mesh is in the wrong place")
		assert(fine.Color == plain.Color and fine.Material == plain.Material, "The finer mesh has another paint")
	end
end
FullSkin.take(laid)
assert(plain.Transparency == 0 and #gun:GetDescendants() == before and gun.Skin, "Something of the finer meshes stays")
-- Players see the open side with the lava from both sides of the mech, and the arm is always between the wheel and the mech.
for _, x in { 20, -20 } do
	local spot = CFrame.new(x, -10, 5)
	local one = PartBlock.create(WHEEL, 1, spot)
	local joint = one:FindFirstChild("SkinJoint")
	assert(joint.C0 == CFrame.new(), "The wheel starts out rolled")
	-- Both roll the same way, whichever way the model is turned.
	joint.C0 = CFrame.Angles(-1, 0, 0)
	one.Skin.PrimaryPart.CFrame = one.CFrame * joint.C0 * joint.C1:Inverse()
	local full = assert(FullSkin.put(one, one.Skin)).skin
	for _, model in { one.Skin, full } do
		local arm = piece(model, "Hardware", "Hardware.Fork")
		local place = spot * arm:FindFirstChildWhichIsA("Weld").C0
		assert(math.abs(place.Position.X) < math.abs(x), `The arm of the wheel at {x} is on its outside`)
		assert(math.abs(place.Position.Y - spot.Position.Y - ARM.Y) < 1e-3, "The arm rolls along")
	end
end
-- A ram plate is a structure, whose biggest mesh is the block that gets hit. As a showpiece it still gets its full model up close.
local RAM = "ForbiddenRamPlate2"
modelOf(RAM, { { name = "Body_Primary", channel = "Primary", at = Vector3.new(0, 0, 0) } })
modelOf(
	`{RAM}Full`,
	{ { name = "Body_Primary", channel = "Primary", at = Vector3.new(0, 0, 0), bones = { Main = ROCK } } }
)
isClient = false
local ram = PartBlock.create(RAM, 1, CFrame.new())
assert(FullSkin.put(ram, ram:FindFirstChild("Skin") or Instance.new("Model")), "The clock of the ram plate never moves")
-- The rotor of a drone has a joint of its own, which src/client/Walk.luau finds as `Fan1` and turns, whether or not the scene of
-- the part moves other pieces too. In Studio on 2026-12-22 the rotor stood still, because only tracks and pads got that joint.
for _, id in { "JunkDrone", "SalvageDrone", "RiotDrone" } do
	modelOf(id, {
		{ name = "Body_Primary", channel = "Primary", at = FOOT },
		{ name = "Body_Accent.Fan", channel = "Accent", at = HEAD },
	})
	models:FindFirstChild(id):FindFirstChild("Accent"):FindFirstChild("Body_Accent.Fan"):SetAttribute("Fan", true)
	local drone = PartBlock.create(id, 1, CFrame.new())
	local link = drone:FindFirstChild("Fan1")
	assert(link and link:IsA("ObjectValue") and link.Value, `The rotor of the {id} can't turn`)
	assert(link.Value.Part1 == piece(drone.Skin, "Accent", "Accent.Fan"), `Another piece of the {id} turns`)
	assert(isAt(link.Value:GetAttribute("Rest").Position, HEAD), `The rotor of the {id} turns about the wrong point`)
	-- The rest of the model holds on without it.
	assert(piece(drone.Skin, "Primary", "Primary"):FindFirstChild("Hold"), `The body of the {id} hangs on nothing`)
end
-- A propeller at the nose turns about the line it flies along, not about its up line, and it doesn't leave its place. In Studio on
-- 2026-12-22 the one of the War Hawk stood still.
modelOf("WarlordDrone", {
	{ name = "Body_Primary", channel = "Primary", at = FOOT },
	{ name = "Body_Accent.Fan", channel = "Accent", at = HEAD },
})
local propeller = models:FindFirstChild("WarlordDrone"):FindFirstChild("Accent"):FindFirstChild("Body_Accent.Fan")
propeller:SetAttribute("Fan", true)
propeller.Size = Vector3.new(11, 11, 3)
local hawk = PartBlock.create("WarlordDrone", 1, CFrame.new())
local hold = hawk:FindFirstChild("Fan1").Value
assert(math.abs(hold:GetAttribute("Rest").UpVector.Z) > 0.999, "The propeller turns about the wrong line")
assert(isAt((hold.C0 * hold.C1:Inverse()).Position, HEAD), "The propeller hangs in the wrong place")
assert(isAt((hold.C0 * hold.C1:Inverse()).UpVector, Vector3.yAxis), "The propeller lies on its side")
-- What glows on the blades of a rotor turns about the hub with them, even when its own middle is somewhere else. In Studio on
-- 2026-12-24 the glow of two rotors turned about a point 4 to 6 studs beside the hub, and swung away from the blades.
modelOf("GodRotor", {
	{ name = "Body_Primary.Fan", channel = "Primary", at = Vector3.new(0, 2, 0) },
	{ name = "Body_Glow.Fan", channel = "Glow", at = Vector3.new(4, 5, -2) },
})
for _, name in { "Primary", "Glow" } do
	models:FindFirstChild("GodRotor"):FindFirstChild(name):FindFirstChild(`Body_{name}.Fan`):SetAttribute("Fan", true)
end
local rotor = PartBlock.create("GodRotor", 1, at)
for index = 1, 2 do
	local link = rotor:FindFirstChild(`Fan{index}`)
	assert(link and link.Value, "The blades or their glow can't turn")
	local joint = link.Value
	local rest = joint:GetAttribute("Rest")
	assert(rest.Position.X == 0 and rest.Position.Z == 0, `{joint.Part1.Name} turns about a point beside the hub`)
	assert(math.abs(rest.UpVector.Y) > 0.999, `{joint.Part1.Name} turns about the wrong line`)
	-- Before it turns, it is where the model has it.
	local rests = if joint.Part1.Name == "Body_Glow.Fan" then Vector3.new(4, 5, -2) else Vector3.new(0, 2, 0)
	assert(isAt((joint.C0 * joint.C1:Inverse()).Position, rests), `{joint.Part1.Name} hangs in the wrong place`)
end
-- A drone without a rotor still gets a joint for each piece that its scene moves.
modelOf("ColossusDrone", { { name = "Body_Primary", channel = "Primary", at = FOOT } })
local still = PartBlock.create("ColossusDrone", 1, CFrame.new())
assert(not still:FindFirstChild("Fan1") and piece(still.Skin, "Primary", "Primary"):FindFirstChild("Hold"), "No joint")
print("ok: showpieces stand upright on every side, and the full model covers the light one up close")

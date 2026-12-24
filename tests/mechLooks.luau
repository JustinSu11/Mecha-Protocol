-- The Overgrown look on a mech, as every player's device shows it: moss on top of the body, plants down its sides, and all
-- of it gone together with the cubes it grew on.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Instance, Vector3 = roblox.CFrame, roblox.Instance, roblox.Vector3

-- Events, kept by the instance and the name of the event.
local listeners: { [any]: { [string]: { () -> () } } } = {}
local function listen(owner: any, name: string, run: (...any) -> ())
	listeners[owner] = listeners[owner] or {}
	listeners[owner][name] = listeners[owner][name] or {}
	table.insert(listeners[owner][name], run)
	return { Disconnect = function() end }
end
local function fire(owner: any, name: string, ...)
	for _, run in listeners[owner] and listeners[owner][name] or {} do
		run(...)
	end
end
for _, name in { "ChildAdded", "ChildRemoved" } do
	roblox.implementProperty("Instance", name, function(instance)
		return {
			Connect = function(_, run)
				return listen(instance, name, run)
			end,
		}
	end)
end

-- Takes away the particles that are still in the air. None are drawn here.
roblox.implementMethod("ParticleEmitter", "Clear", function() end)

local mechs, replicated = Instance.new("Folder"), Instance.new("Folder")
local models, pieces = Instance.new("Folder"), Instance.new("Model")
models.Name, models.Parent = "LookModels", replicated
pieces.Name, pieces.Parent = "Overgrown", models
for _, name in { "Top1", "Top1Glow", "Top2", "Top2Glow", "Edge", "EdgeGlow", "Spray", "Vine", "VineGlow" } do
	local piece = Instance.new("MeshPart")
	piece.Name, piece.Size, piece.Parent = name, Vector3.new(10, 2, 10), pieces
	-- The middle of the mesh is one stud above where it is held.
	piece.PivotOffset = CFrame.new(0, -1, 0)
end

local heartbeat = {}
local camera = { CFrame = CFrame.new(0, 0, 200) }
local touch = roblox.Enum.PreferredInput.Touch
local input = { PreferredInput = roblox.Enum.PreferredInput.KeyboardAndMouse }
local services = {
	GuiService = { ReducedMotionEnabled = true },
	RunService = {
		Heartbeat = {
			Connect = function(_, run)
				return listen(heartbeat, "Beat", run)
			end,
		},
	},
	UserInputService = input,
	ReplicatedStorage = {
		FindFirstChild = function(_, name: string)
			return replicated:FindFirstChild(name)
		end,
		WaitForChild = function()
			return {
				WaitForChild = function(_, name: string)
					return name
				end,
			}
		end,
	},
}
local environment = {
	game = {
		GetService = function(_, name: string)
			return services[name]
		end,
	},
	workspace = {
		CurrentCamera = camera,
		WaitForChild = function()
			return mechs
		end,
	},
	require = function(name: string)
		return require(`../src/shared/{name}`) :: any
	end,
}
for _, name in { "CFrame", "Vector3", "Vector2", "Color3", "ColorSequence", "Enum", "Instance", "NumberRange" } do
	environment[name] = roblox[name]
end
environment.NumberSequence, environment.NumberSequenceKeypoint = roblox.NumberSequence, roblox.NumberSequenceKeypoint
local MechLooks = luau.load(fs.readFile("src/client/MechLooks.luau"), {
	debugName = "MechLooks",
	environment = setmetatable(environment, { __index = getfenv() }),
})()
MechLooks.start()

-- A block of 4 x 2 x 4 cubes on a mech that has turned and moved, with a gun on one of them.
local FRAME = CFrame.new(300, 40, -70) * CFrame.Angles(0, 1, 0)
camera.CFrame = FRAME * CFrame.new(0, 0, 200)
local mech, root = Instance.new("Model"), Instance.new("Part")
root.Name, root.CFrame, root.Parent = "Root", FRAME, mech
mech.PrimaryPart = root
local function block(id: string, size: Vector3, at: Vector3)
	local made = Instance.new("Part")
	made.Name, made.Size, made.CFrame, made.Parent = id, size, FRAME * CFrame.new(at), mech
	-- Lune has no default for this one.
	made.LocalTransparencyModifier = 0
	return made
end
local left = block("JunkCube", Vector3.new(20, 20, 40), Vector3.new(-10, 10, 0))
local right = block("JunkCube", Vector3.new(20, 20, 40), Vector3.new(10, 10, 0))
local gun = block("JunkCannon", Vector3.new(10, 10, 20), Vector3.new(5, 25, 0))
-- It stands on the body and is lower than its cells.
local shield = block("JunkShield", Vector3.new(14, 14, 14), Vector3.new(-5, 27, 5))
mech:SetAttribute("Look", "Overgrown")
mech.Parent = mechs

local function plantsOn(item)
	local found = {}
	for _, part in item:GetChildren() do
		if part:IsA("MeshPart") then
			table.insert(found, part)
		end
	end
	return found
end
fire(heartbeat, "Beat", 1)
local all = 0
for _, cube in { left, right } do
	for _, part in plantsOn(cube) do
		all += 1
		local held = FRAME:ToObjectSpace(part.CFrame * part.PivotOffset).Position
		assert(math.abs(held.Y - 20) < 0.01 or math.abs(held.Y - 10) < 0.01, `a plant is held at {held}`)
		local isTop = string.sub(part.Name, 1, 3) == "Top"
		if isTop then
			assert(math.abs(held.X) < 20 and math.abs(held.Z) < 20, "moss next to the mech")
			assert(not (held.X > 0 and held.X < 10 and math.abs(held.Z) < 10), "moss inside the gun")
		else
			assert(
				math.abs(math.max(math.abs(held.X), math.abs(held.Z)) - 20) < 0.01,
				`a {part.Name} is held at {held}, not at an outer edge`
			)
			-- Its front points away from the mech.
			local front = FRAME:VectorToObjectSpace(part.CFrame.LookVector)
			assert(front:Dot(held * Vector3.new(1, 0, 1)) > 19, "a hanging plant grows into the mech")
		end
		local weld = part:FindFirstChildOfClass("Weld")
		assert(weld and weld.Part0 == cube and weld.Part1 == part, "a plant isn't held by its cube")
		local gap = (cube.CFrame * weld.C0).Position - (part.CFrame * weld.C1).Position
		assert(gap.Magnitude < 0.01, "a plant jumps once it is welded")
		assert(not part.CanCollide and not part.CanQuery and part.Massless, "a plant can be hit")
	end
end
assert(all >= 20, `only {all} pieces on the mech`)
assert(#plantsOn(gun) == 0, "plants cover a gun")
assert(#plantsOn(shield) == 0, "plants hang on a shield")

-- One half breaks off. Its plants go with it, and those on the other half stay the same ones.
local kept = plantsOn(left)
right.Parent = nil
fire(mech, "ChildRemoved", right)
fire(heartbeat, "Beat", 0.01)
for _, part in kept do
	local isEdge = string.sub(part.Name, 1, 3) ~= "Top"
	assert(part.Parent == left or isEdge, "a plant grew again on a cube that nothing happened to")
end
assert(#plantsOn(left) >= #kept, "the broken half took plants of the other one along")

-- Fewer on a phone, and none on a mech far away.
local full = #plantsOn(left)
input.PreferredInput = touch
fire(heartbeat, "Beat", 1)
local light = #plantsOn(left)
assert(light > 0 and light <= 16 and light < full, `{light} pieces on a phone and {full} on a PC`)
camera.CFrame = FRAME * CFrame.new(0, 0, 2000)
fire(heartbeat, "Beat", 1)
assert(#plantsOn(left) == 0, "plants on a mech 2,000 studs away")

-- Blueprint on the same half: every line lies on its outside, the fine grid is on the cubes, and all of it goes away again.
local drawn = Instance.new("Model")
drawn.Name, drawn.Parent = "Blueprint", models
for _, name in { "Line", "Thin", "Rule", "Arrow", "Ring", "Digit2", "Digit4", "Digit0" } do
	local piece = Instance.new("MeshPart")
	piece.Name, piece.Size, piece.Parent = name, Vector3.new(0.5, 0.5, 10), drawn
end
local grid = Instance.new("Texture")
grid.Name, grid.Parent = "Grid", drawn
local band = Instance.new("Beam")
band.Name, band.Parent = "Band", drawn
-- The gun has a model with a barrel that has turned a bit to aim.
local skin, barrel = Instance.new("Model"), Instance.new("MeshPart")
skin.Name, skin.Parent = "Skin", gun
skin:SetAttribute("Model", "GodRailgun")
barrel.Name, barrel.LocalTransparencyModifier, barrel.Parent = "Body_Primary", 0, skin
barrel.CFrame = gun.CFrame * CFrame.Angles(0.3, 0, 0)
local function grids(): number
	local found = 0
	for _, item in left:GetChildren() do
		found += if item:IsA("Texture") then 1 else 0
	end
	return found
end
mech:SetAttribute("Look", "Blueprint")
input.PreferredInput = roblox.Enum.PreferredInput.KeyboardAndMouse
camera.CFrame = FRAME * CFrame.new(0, 0, 200)
fire(heartbeat, "Beat", 1)
local signs, lines = 0, 0
for _, part in plantsOn(left) do
	local at = FRAME:ToObjectSpace(part.CFrame)
	if part.Name == "Line" or part.Name == "Thin" then
		lines += 1
		local ends = at.LookVector * part.Size.Z / 2
		for _, spot in { at.Position + ends, at.Position - ends } do
			local fromMiddle = (spot - Vector3.new(-10, 10, 0)) / Vector3.new(10, 10, 20)
			local reach = math.max(math.abs(fromMiddle.X), math.abs(fromMiddle.Y), math.abs(fromMiddle.Z))
			assert(math.abs(reach - 1) < 0.01, `a line ends at {spot}, not on the outside`)
		end
	elseif part.Name ~= "Rule" then
		signs += 1
	end
end
assert(lines >= 12 and signs > 0, `{lines} lines and {signs} signs on a drawn mech`)
assert(grids() == 6, `{grids()} grids on a block with 6 sides`)
-- Seen in Studio on 2026-12-24: the outline of the body's top was 2 studs too high, because the shield on it held those lines.
assert(#plantsOn(shield) == 0, `{#plantsOn(shield)} lines of the body hang on the shield`)
-- The edges of the gun are held by its barrel, so they turn along when it aims.
local edges = plantsOn(barrel)
assert(#edges >= 8, `{#edges} edges on a gun`)
for _, part in edges do
	local weld = part:FindFirstChildOfClass("Weld")
	assert(part.Name == "Thin" and weld and weld.Part0 == barrel, "an edge isn't held by its barrel")
	assert(
		((barrel.CFrame * weld.C0).Position - part.CFrame.Position).Magnitude < 0.01,
		"an edge jumps once it is welded"
	)
end

-- A cube breaks off in the middle of a step, while the body is down and leaning. What is drawn new is still where the body is, not
-- half a cube away from it.
local moving = Instance.new("Model")
local ground, body = Instance.new("Part"), Instance.new("Part")
ground.Name, ground.CFrame, ground.Parent = "Root", FRAME, moving
body.Name, body.CFrame, body.Parent = "Body", FRAME * CFrame.new(0, -3.5, 0) * CFrame.Angles(0, 0, math.rad(2)), ground
moving.PrimaryPart = ground
local cubes = {}
for _, x in { -10, 10 } do
	local cube = block("JunkCube", Vector3.new(20, 20, 40), Vector3.new(x, 10, 0))
	cube.CFrame, cube.Parent = body.CFrame * CFrame.new(x, 10, 0), moving
	table.insert(cubes, cube)
end
for _, look in { "Blueprint", "Overgrown" } do
	moving:SetAttribute("Look", look)
	moving.Parent = mechs
	fire(heartbeat, "Beat", 1)
	local broken = cubes[2]
	broken.Parent = nil
	fire(moving, "ChildRemoved", broken)
	fire(heartbeat, "Beat", 1)
	local count = 0
	for _, part in plantsOn(cubes[1]) do
		if part.Name ~= "Rule" and not string.find(part.Name, "Digit") then
			count += 1
			local at = cubes[1].CFrame:ToObjectSpace(part.CFrame * part.PivotOffset).Position / Vector3.new(10, 10, 20)
			local reach = math.max(math.abs(at.X), math.abs(at.Y), math.abs(at.Z))
			assert(reach < 1.06, `a {part.Name} of {look} is {reach} halves away from the middle of its cube`)
		end
	end
	assert(count > 5, `{count} pieces of {look} on a cube that is still there`)
	broken.Parent = moving
	fire(moving, "ChildAdded", broken)
end
moving.Parent = nil
fire(mechs, "ChildRemoved", moving)

-- The light climbs. It crosses every wall of the body and the gun, and never sticks out over the end of a wall.
services.GuiService.ReducedMotionEnabled = false
mech:SetAttribute("BodyLow", Vector3.new(-20, 0, -20))
mech:SetAttribute("BodyHigh", Vector3.new(20, 30, 20))
local crossed, glowed, brightest = {}, false, 0
for _ = 1, 100 do
	fire(heartbeat, "Beat", 0.05)
	for _, item in left:GetChildren() do
		if item:IsA("Beam") and item.Enabled then
			crossed[item] = true
			local bottom = FRAME:ToObjectSpace(left.CFrame * item.Attachment0.CFrame)
			local top = FRAME:ToObjectSpace(left.CFrame * item.Attachment1.CFrame)
			assert(bottom.Y > -0.01 and top.Y < 20.01, "light beside a wall")
			-- Seen in Studio on 2026-12-22: the picture fades along a beam. Across the wall, it stood upright.
			assert(math.abs((top.Position - bottom.Position).Unit.Y) > 0.99, "the light fades to the sides")
			assert(math.abs(bottom.UpVector.Y) < 0.01, "the light isn't a line from side to side")
			assert(item.Width0 > (top.Position - bottom.Position).Magnitude, "the light doesn't cross the wall")
		end
	end
	for _, item in barrel:GetChildren() do
		local light = item:IsA("Attachment") and item:FindFirstChildOfClass("ParticleEmitter")
		glowed = glowed or (light and light.Enabled) or false
	end
	for _, part in edges do
		brightest = math.max(brightest, part.Color.R)
	end
end
local count = 0
for _ in crossed do
	count += 1
end
assert(count == 4, `the light crossed {count} of 4 walls`)
assert(glowed and brightest > 0.95, "the light passed the gun without lighting it")

-- A cloaked mech is invisible, so from the first frame on nothing on it lights up or gives off particles. Cloaks.luau only
-- hides parts and pictures.
local function shines(item): number
	local found = 0
	for _, part in item:GetDescendants() do
		if (part:IsA("Beam") or part:IsA("ParticleEmitter")) and part.Enabled then
			found += 1
		end
	end
	return found
end
for _, look in { "Blueprint", "Overgrown" } do
	mech:SetAttribute("Look", look)
	-- The next look around dresses it, and then it is in the middle of lighting up.
	fire(heartbeat, "Beat", 1)
	local lit = false
	for _ = 1, 100 do
		fire(heartbeat, "Beat", 0.05)
		lit = lit or shines(mech) > 0
	end
	assert(lit, `nothing on a {look} mech lights up`)
	-- Right after a look around, and while the light crosses a wall, is when the next look is furthest away.
	fire(heartbeat, "Beat", 1)
	for _ = 1, 100 do
		if shines(mech) > 0 then
			break
		end
		fire(heartbeat, "Beat", 0.05)
	end
	mech:SetAttribute("Cloaked", true)
	for frame = 1, 40 do
		fire(heartbeat, "Beat", 0.05)
		assert(shines(mech) == 0, `a cloaked {look} mech still lights up, {frame} frames after it cloaked`)
	end
	mech:SetAttribute("Cloaked", nil)
	local back = false
	for _ = 1, 100 do
		fire(heartbeat, "Beat", 0.05)
		back = back or shines(mech) > 0
	end
	assert(back, `a {look} mech stays dark after its cloak ends`)
end
camera.CFrame = FRAME * CFrame.new(0, 0, 2000)
fire(heartbeat, "Beat", 1)
assert(#plantsOn(left) == 0 and grids() == 0, "a drawing on a mech 2,000 studs away")
assert(#barrel:GetChildren() == 0, "something stays behind on the gun")
for _, item in left:GetChildren() do
	assert(not item:IsA("Beam") and not item:IsA("Attachment"), "the climbing light stays behind")
end
print(`ok: {all} pieces on a mech, held by their cubes, {light} on a phone`)

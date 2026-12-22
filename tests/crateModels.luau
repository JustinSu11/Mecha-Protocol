--!strict
-- The crates come from models in the place, which tests can't load. So this makes stand-ins of the right size and checks how the
-- client turns, names and opens them, and that its hinges are the ones the models were built with.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local rb = require("@lune/roblox")

local V = rb.Vector3.new
local storage = rb.Instance.new("Folder")
local cases = luau.load(fs.readFile("src/client/CrateModels.luau"), {
	environment = {
		game = {
			GetService = function()
				return storage
			end,
		},
		Instance = rb.Instance,
		Color3 = rb.Color3,
		Vector3 = rb.Vector3,
		CFrame = rb.CFrame,
		Enum = rb.Enum,
	},
	injectGlobals = true,
})()

-- Turns a point of the model's script, with Z up and its front toward +Y, into the game's crate, with its front toward +Z.
local function fromScript(x: number, y: number, z: number, bottom: number)
	return V(-x, z - bottom, y)
end

local scripts = {
	Rustbox = "Rustbox",
	Lockbox = "Lockbox",
	Warden = "WardenCrate",
	Doomsday = "DoomsdayCrate",
	Contraband = "ContrabandCrate",
	Kingpin = "KingpinCrate",
}

-- What every display crate has to be, whatever it is made of.
local function checkCrate(id: string)
	local model, lid = cases.create(id)
	assert(model.Name == id and model.Lid == lid, id)
	assert(#model.Body:GetChildren() > 0 and #lid:GetChildren() > 0, id)
	local lights, low = 0, math.huge
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			assert(part.Anchored and not part.CanCollide and not part.CanTouch and not part.CanQuery, id)
			lights += if part.Name == "Cracks" then 1 else 0
			low = math.min(low, part.CFrame.Position.Y - part.Size.Y / 2)
		end
	end
	assert(lights > 0, `{id} has nothing to light up in the grade's color`)
	assert(math.abs(low) < 0.001, `{id} doesn't stand on the deck`)
	return model, lid
end

local count = 0
for id in require("../src/shared/Crates").list do
	local source = fs.readFile(`models/parts/{assert(scripts[id], id)}.py`)
	local wide, deep, high = string.match(source, "SIZE = %(([%d%.]+), ([%d%.]+), ([%d%.]+)%)")
	local x, y, z, degrees = string.match(source, 'OPEN = %("turn", %((%S+), (%S+), (%S+)%), %(1, 0, 0%), (%d+)%)')
	assert(wide and deep and high and x and y and z and degrees, `{id}: SIZE or OPEN isn't written as expected`)
	local size = V(tonumber(wide), tonumber(high), tonumber(deep))
	local hinge = fromScript(tonumber(x) :: number, tonumber(y) :: number, tonumber(z) :: number, -size.Y / 2)

	-- The hinge stays where it is, and the front of the lid goes up and back by the angle in the script.
	assert((cases.motion(id, 0) * V(1, 2, 3) - V(1, 2, 3)).Magnitude < 0.001, `{id} isn't closed at 0`)
	for step = 0, 23 do
		local moved = cases.motion(id, step / 20) * hinge
		assert((moved - hinge).Magnitude < 0.001, `{id}: the lid leaves its hinge`)
	end
	local reach = cases.motion(id, 1) * (hinge + V(0, 0, 5)) - hinge
	local angle = math.rad(tonumber(degrees) :: number)
	assert((reach - V(0, 5 * math.sin(angle), 5 * math.cos(angle))).Magnitude < 0.001, `{id} opens the wrong way`)

	-- Without a model it is still a box with a lid and a light.
	checkCrate(id)

	-- With one, the front faces the player and nothing else of the template comes along.
	local models = storage:FindFirstChild("CrateCases") or rb.Instance.new("Folder")
	models.Name = "CrateCases"
	models.Parent = storage
	local template = rb.Instance.new("Model")
	template.Name = id
	for _, name in { "Body", "Lid" } do
		local group = rb.Instance.new("Model")
		group.Name = name
		group.Parent = template
		local root = rb.Instance.new("Part")
		root.Name = "Root"
		root.Parent = group
		for _, channel in { "Primary", "Glow" } do
			local part = rb.Instance.new("MeshPart")
			part.Name = `Body_{channel}`
			part.Size = V(size.X, 1, 2)
			part.CFrame = rb.CFrame.new(0, if name == "Body" then 0.5 else hinge.Y + 0.5, 1 - size.Z / 2)
			part.Parent = group
			rb.Instance.new("WeldConstraint").Parent = part
		end
	end
	template.Parent = models
	local model, lid = checkCrate(id)
	assert(#model:GetDescendants() == 6, `{id} brings its root or welds along`)
	for _, part in lid:GetChildren() do
		assert(part.CFrame.Position.Z > 0, `{id}: the front faces away from the player`)
	end
	count += 1
end
assert(count == 6)
print("All six crates stand, face the player and open around their own hinge.")
local aura = luau.load(fs.readFile("src/client/CrateAura.luau"), {
	environment = {
		Instance = rb.Instance,
		Color3 = rb.Color3,
		Vector3 = rb.Vector3,
		CFrame = rb.CFrame,
		Enum = rb.Enum,
	},
	injectGlobals = true,
})()

local previous = 0
for tier, id in { "Rustbox", "Lockbox", "Warden", "Doomsday", "Contraband", "Kingpin" } do
	local parent = rb.Instance.new("Folder")
	local update = aura.build(parent, id, false)
	if tier < 3 then
		assert(not update and #parent:GetChildren() == 0)
	else
		assert(update)
		update(rb.CFrame.identity, 0, 0.5, 0)
		local first = parent.CrateAura.Glint.Size
		update(rb.CFrame.identity, 0.37, 1, 0)
		assert(first ~= parent.CrateAura.Glint.Size)
		local parts = parent:GetDescendants()
		assert(#parts > previous and #parts <= 65)
		previous = #parts
		for _, p in parts do
			if p:IsA("BasePart") then
				assert(p.Anchored and not p.CanCollide and not p.CanQuery and not p.CanTouch)
			end
		end
	end
end
-- The King's arcs turn with the lid. The stone stays fixed on the body.
local parent = rb.Instance.new("Folder")
local update = assert(aura.build(parent, "Kingpin", false))
local root = rb.CFrame.new(4, 2, 8) * rb.CFrame.Angles(0, 0.8, 0)
update(root, 1, 1, 0)
local fx = parent.CrateAura
local glint = fx.Glint.CFrame.Position
local closed = {}
for _, part in fx:GetChildren() do
	if part.Name == "Filament" then
		closed[part] = root:PointToObjectSpace(part.CFrame.Position)
	end
end
assert(next(closed))
for _, fraction in { 0.5, 1 } do
	local lid = root * cases.motion("Kingpin", fraction)
	update(root, 1, 1, fraction, lid)
	for part, point in closed do
		assert((lid:PointToObjectSpace(part.CFrame.Position) - point).Magnitude < 0.001, "arc detached from lid")
	end
	assert((fx.Glint.CFrame.Position - glint).Magnitude < 0.001, "stone moved with lid")
end

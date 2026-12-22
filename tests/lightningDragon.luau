-- Plays the lightning dragon with the real client code, with stand-ins for the game's services. What it should do comes from
-- the film Justin approved on 2026-12-22 (docs/references/lightning-dragon): it moves all the time, a charge runs from the
-- tail to the head, and static goes off everywhere right after.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local Motion = require("../src/shared/LightningDragon")
local Paint = require("../src/shared/Paint")
local Parts = require("../src/shared/Parts")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local part = assert(Parts.list[Motion.ID], "The dragon is on a part that doesn't exist")
assert(
	Parts.jobs[Motion.ID] == "Emp" and part.grade == 12,
	"Justin said it goes on a part with rarities: the Forbidden EMP"
)

-- The model and the movement come from the same bones.
local pose = serde.decode("json", fs.readFile("models/parts/ForbiddenEmp2.json"))
for name, at in pose.at do
	local mine = if name == "Jaw" then Motion.jaw.at else (Motion.bones[name] and Motion.bones[name].at)
	assert(mine, `{name} is in the model, but nothing moves it`)
	for i = 1, 3 do
		assert(math.abs(mine[i] - at[i]) < 0.01, `{name} is somewhere else in the model`)
	end
end
for name, bone in Motion.bones do
	assert(pose.at[name], `The model has no {name}`)
	local first, last = { Motion.sway(bone, 0) }, { Motion.sway(bone, Motion.SECONDS) }
	local most = 0
	for tick = 0, 80 do
		local now = { Motion.sway(bone, tick / 80 * Motion.SECONDS) }
		most = math.max(most, math.abs(now[1]), math.abs(now[2]), math.abs(now[3]))
	end
	for i = 1, 6 do
		assert(math.abs(first[i] - last[i]) < 1e-6, `{name} jumps when the loop starts over`)
		assert(math.abs(first[i]) < 0.05, `{name} jumps when it starts to move`)
	end
	-- The part's neighbors are right next to it.
	assert(most > 0.03 and most < 1, `{name} moves {most} studs`)
end

local wasAt = 1
local sawCharge, sawBurst = false, false
for tick = 0, 399 do
	local now = tick / 400 * Motion.SECONDS / 2
	local charge, burst = Motion.charge(now), Motion.burst(now)
	if charge then
		assert(charge <= wasAt and charge >= 0, "The charge runs from the tail to the head")
		assert(not sawBurst, "The charge comes first")
		wasAt, sawCharge = charge, true
	end
	if burst > 0 then
		assert(sawCharge and not charge, "The burst comes after the charge")
		sawBurst = true
	end
end
assert(sawCharge and sawBurst and wasAt < 0.05, "The charge never reached the head")
for i, gap in Motion.gaps do
	local a, b = gap.at, gap.to
	local far = math.sqrt((a[1] - b[1]) ^ 2 + (a[2] - b[2]) ^ 2 + (a[3] - b[3]) ^ 2)
	assert(gap.rock ~= gap.other and far < 4.5, `Gap {i}: static only jumps between close boulders`)
end

-- Stand-ins from here on.
local function thing(class: string): any
	local self = { ClassName = class, children = {}, attributes = {}, Enabled = true }
	local parent = nil
	local methods = {}
	function methods.IsA(_, name)
		return name == class or (name == "BasePart" and class == "Part")
	end
	function methods.GetChildren()
		return table.clone(self.children)
	end
	function methods.GetDescendants()
		local all = {}
		for _, child in self.children do
			table.insert(all, child)
			for _, deeper in child:GetDescendants() do
				table.insert(all, deeper)
			end
		end
		return all
	end
	function methods.FindFirstChild(_, name)
		for _, child in self.children do
			if child.Name == name then
				return child
			end
		end
		return nil
	end
	function methods.FindFirstChildWhichIsA(_, name)
		for _, child in methods.GetDescendants() do
			if child:IsA(name) then
				return child
			end
		end
		return nil
	end
	function methods.GetAttribute(_, name)
		return self.attributes[name]
	end
	function methods.Destroy(object)
		object.Parent = nil
	end
	return setmetatable({}, {
		__index = function(_, key)
			if key == "Parent" then
				return parent
			end
			return methods[key] or self[key]
		end,
		__newindex = function(object, key, value)
			if key ~= "Parent" then
				self[key] = value
				return
			end
			if parent then
				table.remove(parent.children, table.find(parent.children, object))
			end
			parent = value
			if value then
				table.insert(value.children, object)
			end
		end,
	})
end

local names = table.clone(pose.at)
names.Orbit = Motion.CORE
local function dragonAt(mechs, x: number)
	local mech, block, skin = thing("Model"), thing("Part"), thing("Model")
	block.Name, block.Position, block.CFrame = Motion.ID, Vector3.new(x, 0, 0), CFrame.new(x, 0, 0)
	skin.Name, skin.PrimaryPart = "Skin", thing("Part")
	skin.PrimaryPart.Name, skin.PrimaryPart.CFrame, skin.PrimaryPart.Parent = "Root", block.CFrame, skin
	block.LocalTransparencyModifier = 0
	skin.Parent, block.Parent, mech.Parent = block, mech, mechs
	return { mech = mech, block = block, skin = skin }
end
-- The full model with bones, which tests/showpieces.luau tests. It only exists while a dragon moves.
local isInPlace = true
local FullSkin = {
	has = function()
		return isInPlace
	end,
	put = function(block)
		local full = thing("Model")
		for name in names do
			local bone = thing("Bone")
			bone.Name, bone.Transform, bone.Parent = name, CFrame.new(), full
		end
		local glow, cracks = thing("Folder"), thing("Part")
		glow.Name, cracks.Name = "Glow", "Cracks"
		cracks.Parent, glow.Parent = glow, full
		full.Name, full.Parent = "FullSkin", block
		return { skin = full, under = {} }
	end,
	take = function(cover)
		cover.skin:Destroy()
	end,
}

local clock, frame, input = 0, nil :: any, "KeyboardAndMouse"
local mechs = thing("Folder")
local calm = { ReducedMotionEnabled = false }
local modules = {
	Detail = require("../src/shared/Detail"),
	EffectColor = require("../src/shared/EffectColor"),
	FullSkin = FullSkin,
	LightningDragon = Motion,
	Upright = { ATTRIBUTE = "Scene" },
	WorkingParts = {
		of = function(mech)
			return mech:GetChildren()
		end,
	},
}
local folder = {}
function folder.WaitForChild(_, name: string)
	return if modules[name] then { module = name } else folder
end
local services = {
	GuiService = calm,
	ReplicatedStorage = folder,
	RunService = {
		PreRender = {
			Connect = function(_, run)
				frame = run
			end,
		},
	},
	UserInputService = setmetatable({}, {
		__index = function()
			return input
		end,
	}),
}
local kinds = setmetatable({}, {
	__index = function(_, kind)
		return setmetatable({}, {
			__index = function(_, name)
				return if kind == "PreferredInput" then name else `{kind}.{name}`
			end,
		})
	end,
})
local function values(...)
	return { ... }
end
local module = luau.load(luau.compile(fs.readFile("src/client/LightningDragon.luau")), {
	debugName = "LightningDragon",
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = { Parent = folder },
		require = function(what)
			return modules[what.module]
		end,
		workspace = {
			CurrentCamera = { CFrame = CFrame.new(0, 0, 0) },
			WaitForChild = function()
				return mechs
			end,
		},
		os = {
			clock = function()
				return clock
			end,
		},
		Random = {
			new = function()
				return {
					NextNumber = function(_, a, b)
						return a + (b - a) * math.random()
					end,
					NextInteger = function(_, a, b)
						return math.random(a, b)
					end,
					NextUnitVector = function()
						return Vector3.new(math.random() - 0.5, math.random() - 0.5, 0.1).Unit
					end,
				}
			end,
		},
		Instance = { new = thing },
		Enum = kinds,
		CFrame = setmetatable({ identity = CFrame.new() }, { __index = CFrame }),
		Vector3 = setmetatable({ yAxis = Vector3.new(0, 1, 0), one = Vector3.new(1, 1, 1) }, { __index = Vector3 }),
		Vector2 = setmetatable({ zero = roblox.Vector2.new(0, 0) }, { __index = roblox.Vector2 }),
		Color3 = roblox.Color3,
		ColorSequence = { new = values },
		NumberSequence = { new = values },
		NumberSequenceKeypoint = { new = values },
		NumberRange = { new = values },
	},
})()
module.start()

local function run(seconds: number, each: (() -> ())?)
	for _ = 1, seconds * 60 do
		clock += 1 / 60
		frame(1 / 60)
		if each then
			each()
		end
	end
end
local function bone(dragon, name: string)
	return dragon.block:FindFirstChild("FullSkin"):FindFirstChild(name)
end
local function effect(dragon)
	return dragon.block:FindFirstChild("LightningDragon")
end
local function sparksOf(dragon): number
	local on = 0
	for _, item in effect(dragon):GetChildren() do
		on += if item:IsA("Beam") and item.Enabled then 1 else 0
	end
	return on
end

local near = dragonAt(mechs, 60)
run(0.5)
assert(effect(near), "A dragon that is close shows its effect")
local farthest: { [string]: number } = {}
local mostSparks, calmSparks, rest = 0, 0, 0
local brightest, calmest = 0, 0
run(Motion.SECONDS, function()
	for name in names do
		local change = bone(near, name).Transform
		local angle =
			math.acos(math.clamp((change.RightVector.X + change.UpVector.Y - change.LookVector.Z - 1) / 2, -1, 1))
		farthest[name] = math.max(farthest[name] or 0, change.Position.Magnitude, angle)
	end
	local cracks = bone(near, "Glow"):GetChildren()[1].Color
	local light = cracks.R + cracks.G + cracks.B
	if Motion.burst(clock % Motion.SECONDS) > 0 then
		brightest = math.max(brightest, light)
	else
		calmest = math.max(calmest, light)
	end
	local on = sparksOf(near)
	mostSparks = math.max(mostSparks, on)
	local now = clock % Motion.SECONDS
	if Motion.burst(now) == 0 and not Motion.charge(now) then
		calmSparks += on
		rest += 1
	end
end)
for name in names do
	assert(farthest[name] > 0.03, `{name} never moves`)
end
assert(brightest > calmest * 1.15, "The cracks don't light up after a charge")
assert(farthest.Jaw > 0.3, "It never opens its mouth for the charge")
assert(
	calmSparks > 0 and mostSparks > calmSparks / rest * 1.5,
	"Static is there all the time and goes off after a charge"
)

-- The teeth stay on the head: the jaw's own place moves exactly as far as the head carries it.
local headAt, jawAt = Motion.bones.Spine1.at, Motion.jaw.at
local head = CFrame.new(headAt[1], headAt[2], headAt[3])
local jaw = CFrame.new(jawAt[1], jawAt[2], jawAt[3])
local carried = head * bone(near, "Spine1").Transform * head:Inverse() * jaw.Position
local real = (jaw * bone(near, "Jaw").Transform).Position
assert((carried - real).Magnitude < 1e-3, "The jaw comes off the head")

-- It rests in its pose again when it stops, and leaves nothing behind.
local function isStill(dragon): boolean
	return effect(dragon) == nil and dragon.block:FindFirstChild("FullSkin") == nil
end
near.mech.attributes.Cloaked = true
run(1 / 60)
assert(isStill(near), "A cloaked mech still shows its dragon")
near.mech.attributes.Cloaked = nil
run(0.5)
assert(effect(near), "It comes back after a cloak")
-- A part that fades because it is in the way of the player's aim takes its effect along. In Studio the black hole stayed in midair.
near.block.LocalTransparencyModifier = 0.9
run(1 / 60)
assert(isStill(near), "The black hole stays when its part fades")
run(0.5)
assert(isStill(near) and not near.block:FindFirstChild("RestingDragon"), "It comes back on a faded part")
near.block.LocalTransparencyModifier = 0
run(0.5)
assert(effect(near), "It doesn't come back after the fade")
calm.ReducedMotionEnabled = true
run(0.5)
assert(isStill(near), "It moves for a player who asked for less motion")
calm.ReducedMotionEnabled = false

-- The black hole: gas winds inward in a disk, faster toward the middle, and a ring goes out after each charge.
-- The part has no picture of its own: Justin chose that on 2026-12-22, so everything comes with Roblox.
local farOut, turns = 0, math.huge
for _, look in Motion.DISK do
	assert(look.radius > farOut and math.abs(look.turns) < turns, "The disk isn't faster toward the middle")
	farOut, turns = look.radius, math.abs(look.turns)
end
local function rings(of): { any }
	local found = {}
	for _, item in effect(of):GetDescendants() do
		assert(
			item.Texture == nil or string.find(item.Texture, "^rbxasset://"),
			"The effect needs a picture that somebody has to upload"
		)
		if item.Name == "Ring" then
			table.insert(found, item)
		end
	end
	return found
end
run(0.5)
local facing = 0
for _, item in rings(near) do
	local from, to = item.Attachment0.CFrame, item.Attachment1.CFrame
	-- Both halves bow out to different sides, and where the light arrives it keeps its direction.
	assert((from.Position + to.Position).Magnitude < 1e-3, "A ring isn't around the core")
	assert(math.abs(from.RightVector:Dot(from.Position)) < 1e-3, "A ring has a corner")
	assert((from.RightVector + to.RightVector).Magnitude < 1e-3, "A ring has a corner")
	if not item.Texture then
		facing += 1
		-- The camera of this test looks along Z.
		assert(math.abs(from.Position.Z) < 1e-3 and math.abs(from.RightVector.Z) < 1e-3, "The bent light looks away")
	end
end
assert(facing >= 2, "The hole bends no light")
-- After each charge a ring races outward, and it fades on its way.
local went, clear, pulses, reach = 0, 1, 0, 0
run(0.5)
run(Motion.SECONDS, function()
	for _, item in effect(near):GetDescendants() do
		if item.Name == "Wave" and item.Enabled then
			local far = item.Attachment0.CFrame.Position.Magnitude
			if far < went or went == 0 then
				-- One may already be on its way when the loop starts.
				pulses += if far < 4 then 1 else 0
			else
				assert(item.Transparency[1] >= clear, "The ring doesn't fade")
			end
			went, clear, reach = far, item.Transparency[1], math.max(reach, far)
			return
		end
	end
	went = 0
end)
assert(pulses == 2, `{pulses} rings in a loop with two charges`)
assert(reach > 7, "The ring doesn't get past the boulders")

-- On a slope or in a turn, the model leans and bounces with the mech's body while the block that gets hit stays. In Studio the
-- black hole was up to 19 studs away from its dragon then.
local hold = effect(near):FindFirstChildWhichIsA("Weld")
assert(hold and hold.Part0 == near.skin.PrimaryPart, "The black hole doesn't move with the dragon")

-- On a wall, the black hole turns with its dragon, and its glow on the foot stays with the foot.
local function footGlow(): any
	for _, item in effect(near):GetDescendants() do
		if item.ClassName == "Attachment" and item.Name == "Foot" then
			return effect(near).CFrame * item.CFrame
		end
	end
	return nil
end
local footWas, wall = footGlow(), CFrame.new(0, 1, 2) * CFrame.Angles(math.rad(90), 0, 0)
near.mech.attributes.Cloaked = true
run(1 / 60)
near.mech.attributes.Cloaked, near.block.attributes.Scene = nil, wall
run(0.5)
local core = near.block.CFrame * wall * CFrame.new(Motion.CORE[1], Motion.CORE[2], Motion.CORE[3])
assert((effect(near).CFrame.Position - core.Position).Magnitude < 1e-3, "The black hole isn't under its dragon")
assert(footWas and (footGlow().Position - footWas.Position).Magnitude < 1e-3, "The glow on the foot came off")
near.block.attributes.Scene = nil

-- Without its full model in the place, nothing moves over the light one.
isInPlace = false
run(0.5)
assert(isStill(near), "An effect without its dragon")
isInPlace = true
run(0.5)

-- The color that the owner picks for the effects changes all of it, and taking it off brings the usual colors back.
local green = 0
for i, color in Paint.palette do
	if color.rgb[2] > color.rgb[1] + 60 and color.rgb[2] > color.rgb[3] + 60 then
		green = i
	end
end
assert(Motion.colors(nil) == Motion.COLORS and Motion.colors(0) == Motion.COLORS, "Unpainted effects changed color")
for name, color in Motion.colors(green) do
	assert(color[2] >= color[1] and color[2] >= color[3], `{name} didn't turn green`)
end
local usual = effect(near)
near.block.attributes.Effects = green
run(0.5)
assert(effect(near) and effect(near) ~= usual, "A new color doesn't show")
near.block.attributes.Effects = nil
run(0.5)

-- A crowd of 32 costs no more than a few.
for i = 1, 31 do
	dragonAt(mechs, 60 + i * 5)
end
local function moving(): number
	local count = 0
	for _, mech in mechs:GetChildren() do
		count += if mech:GetChildren()[1]:FindFirstChild("LightningDragon") then 1 else 0
	end
	return count
end
run(0.5)
assert(moving() <= 3 and effect(near), `{moving()} dragons move at once`)

-- All others keep a still disk in the same colors, so that nothing changes color when someone walks up to one.
local function resting(): { any }
	local found = {}
	for _, mech in mechs:GetChildren() do
		local block = mech:GetChildren()[1]
		local still = block and block:FindFirstChild("RestingDragon")
		if still then
			assert(not block:FindFirstChild("LightningDragon"), "A dragon has its black hole twice")
			table.insert(found, { block = block, still = still })
		end
	end
	return found
end
assert(#resting() == 32 - moving(), "A dragon that rests has a dull core")
local seen: { [string]: boolean } = {}
for _, item in effect(near):GetDescendants() do
	if item.Name == "Ring" or item.Name == "Glow" then
		local color = item.Color[1]
		seen[`{color.R} {color.G} {color.B}`] = true
	end
end
local one = resting()[1]
local parts = 0
for _, item in one.still:GetDescendants() do
	if item.Name == "Ring" or item.Name == "Glow" then
		local color = item.Color[1]
		assert(seen[`{color.R} {color.G} {color.B}`], "The disk changes color up close")
		assert(item.Name == "Glow" or item.TextureSpeed == 0, "A disk moves on a dragon that rests")
		parts += 1
	end
end
assert(parts >= 5, "It has no disk or no glow")
one.block.Parent.attributes.Cloaked = true
run(1 / 60)
assert(not one.block:FindFirstChild("RestingDragon"), "A cloaked mech still shows its black hole")
one.block.Parent.attributes.Cloaked = nil
run(0.5)
input = "Touch"
run(0.5)
assert(moving() == 1, "On a phone only the closest one moves")
near.block.Parent = nil
run(1 / 60)
assert(isStill(near), "A part that broke off still shows its dragon")
print(`ok: the lightning dragon's loop, its charge and static, a crowd of 32 mechs, phones, cloaks and less motion`)

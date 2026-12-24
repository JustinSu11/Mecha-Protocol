--!strict
-- Justin approved four strengths on 2026-12-21: Junk to Street, Riot to Siege, Warlord to Cataclysm, and Extinction to
-- Forbidden. A crate lands, rattles, bursts after 2 seconds and is over after 5.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local rb = require("@lune/roblox")
local Celebration = require("../src/shared/Celebration")
local GameSound = require("../src/shared/GameSound")
local Crates = require("../src/shared/Crates")
local Vfx = require("../src/shared/Vfx")

-- The rarer the part, the bigger the show.
local GROUPS = { { 1, 3 }, { 4, 6 }, { 7, 9 }, { 10, 12 } }
for at, group in GROUPS do
	local look = Celebration.look(group[1])
	assert(look == Celebration.look(group[2]), `grades {group[1]} to {group[2]} get the same show`)
	local before = GROUPS[at - 1]
	if before then
		local weaker = Celebration.look(before[1])
		assert(look.beam > weaker.beam and look.sparks > weaker.sparks and look.light > weaker.light, "it gets bigger")
	end
end
assert(Celebration.look(3).beam == 0 and Celebration.look(9).rings == 2 and Celebration.look(12).rings == 3)
assert(Celebration.look(9).bolts == 0 and Celebration.look(10).bolts > 0, "only the last group gets lightning")

-- The server's alert waits until the crate is open, or it gives the part away.
assert(Crates.OPENING_TIME == 5 and Celebration.ENDS == 5 and Celebration.BURST == 2)
assert(Celebration.height(0) == 1 and Celebration.height(0.42) == 0, "it lands after 0.42 seconds")
assert(Celebration.charge(0.5) == 0 and Celebration.charge(1.9) > 0.9 and Celebration.charge(2) == 0)
for step = 0, 199 do
	assert(Celebration.lid(step / 100) < 0.05, "the lid stays shut until the burst, so nobody sees inside")
end
assert(Celebration.lid(2.3) > 0.9 and math.abs(Celebration.lid(4) - 1) < 0.01, "then it swings open")
assert(Celebration.glow(1.9) == 0 and Celebration.glow(3) == 1 and Celebration.glow(5) == 0, "the light fades out")

-- Whatever is thrown bounces lower each time, never sinks into the floor and comes to rest.
local peak, along = 0, 0
for step = 0, 800 do
	local height, _, far = Celebration.thrown(8, 20, 36, 0.42, 0.58, step / 100)
	assert(height >= -0.001 and far >= along, "it stays above the floor and never flies back")
	along = far
	if step >= 145 then
		peak = math.max(peak, height)
	end
end
-- From 8 studs up at 20 a second it hits the floor at about 31 studs a second, so 0.42 of that lifts it 2.4 studs.
assert(peak > 1 and peak < 3, "it bounces, and lower than it was thrown")

-- Danny's agent, 2026-12-21: a grade 10 Contraband lost its nearly white lid in the light. Its metal is D3DEDB, which
-- throws back 72% of the light, so more than 1 of it would come out white. Doomsday and Kingpin keep all of theirs.
assert(Celebration.look(10).light * Celebration.lightShare("Contraband") * 0.72 < 1, "the pale lid keeps its color")
assert(Celebration.lightShare("Kingpin") == 1 and Celebration.lightShare("Doomsday") == 1)
local function flash(share: number): number
	for _, layer in Celebration.burst(10, { 255, 111, 181 }, share).layers do
		if layer.kind == "Light" then
			return layer.from
		end
	end
	error("the burst has a light")
end
assert(flash(0.2) < flash(1) / 4, "the flash is weaker there too")

-- Each strength keeps to the limits of the other effects.
for grade = 1, 12 do
	local burst = Celebration.burst(grade, { 255, 60, 60 }, 1)
	assert(Vfx.puffs(burst, false) <= Vfx.MOST_PUFFS, "too many particles")
	assert(Vfx.puffs(burst, true) <= Vfx.MOST_LIGHT_PUFFS, "too many particles for a phone")
	local layers: { [number]: boolean } = {}
	for _, layer in burst.layers do
		-- Danny's agent, 2026-12-21: at grade 8 the glow hid the open lid.
		assert(layer.layer ~= 2 or (layer.clear or 0) >= 0.5, "the open lid shows through the glow")
		layers[layer.layer] = true
	end
	for number = 1, #Vfx.LAYERS do
		assert(layers[number] or burst.skipped[number], `layer {number} is missing`)
	end
end
-- Play the whole show without Studio, for each strength, on a computer, a phone and with less motion.
rb.implementMethod("WorldRoot", "BulkMoveTo", function(_, parts: { any }, poses: { any })
	assert(#parts == #poses, "each moved part needs its place")
	for at, part in parts do
		part.CFrame = poses[at]
		assert(poses[at].Position.Y >= 19.9, "something sank into the deck")
	end
end)
rb.implementMethod("Sound", "Play", function() end)
local world = rb.Instance.new("Workspace")
local terrain = rb.Instance.new("Terrain")
terrain.Parent = world
local storage = rb.Instance.new("ReplicatedStorage")
local settings = { ReducedMotionEnabled = false }
local input = { PreferredInput = rb.Enum.PreferredInput.KeyboardAndMouse }
local shown = 0
local heard: { string } = {}
-- Whether the player asked for fewer flashes.
local fewer = false
local modules = {
	PlayerSettings = {
		hasFewerFlashes = function()
			return fewer
		end,
		flash = function(strength: number)
			return if fewer then strength / 2 else strength
		end,
	},
	Celebration = Celebration,
	GameSound = GameSound,
	Bursts = {
		show = function()
			shown += 1
		end,
	},
	GameSounds = {
		play = function(name: string)
			table.insert(heard, name)
			return true
		end,
		stop = function(name: string)
			table.insert(heard, `no {name}`)
		end,
	},
}
local environment = {
	game = {
		GetService = function(_, name: string): any
			return if name == "GuiService"
				then settings
				elseif name == "UserInputService" then input
				else {
					WaitForChild = function()
						return {
							WaitForChild = function(_, module: string)
								return module
							end,
						}
					end,
					FindFirstChild = function(_, child: string)
						return storage:FindFirstChild(child)
					end,
				}
		end,
	},
	script = { Parent = {
		WaitForChild = function(_, module: string)
			return module
		end,
	} },
	require = function(module: string)
		return (modules :: any)[module]
	end,
	workspace = world,
}
for _, name in
	{
		"Instance",
		"Color3",
		"Vector3",
		"Vector2",
		"CFrame",
		"Enum",
		"ColorSequence",
		"NumberSequence",
		"NumberSequenceKeypoint",
		"NumberRange",
	}
do
	(environment :: any)[name] = (rb :: any)[name]
end
-- Lune has no random numbers of Roblox's kind.
(environment :: any).Random = {
	new = function()
		return {
			NextNumber = function(_, from: number?, to: number?): number
				return (from or 0) + math.random() * ((to or 1) - (from or 0))
			end,
			NextUnitVector = function()
				return rb.Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() + 0.1).Unit
			end,
		}
	end,
}
local CrateBurst =
	luau.load(fs.readFile("src/client/CrateBurst.luau"), { environment = environment, injectGlobals = true })()
local most: { [string]: number } = {}
for _, device in { "PC", "Phone", "Still" } do
	input.PreferredInput = if device == "Phone"
		then rb.Enum.PreferredInput.Touch
		else rb.Enum.PreferredInput.KeyboardAndMouse
	settings.ReducedMotionEnabled = device == "Still"
	for _, grade in { 1, 4, 7, 12 } do
		shown = 0
		table.clear(heard)
		local burst = CrateBurst.build(rb.CFrame.new(50, 20, -70), 8, grade, rb.Color3.new(1, 0.2, 0.2), 1)
		for frame = 0, 300 do
			burst.update(frame / 60)
		end
		most[device] = #world.CrateBurst:GetChildren()
		assert(shown == 2, "the landing and the burst each show once")
		local opens = { [1] = 1, [4] = 2, [7] = 3, [12] = 4 }
		assert(table.concat(heard, " ") == `CrateLand CrateRattle CrateOpen{opens[grade]}`, table.concat(heard, " "))
		burst.destroy()
		assert(not world:FindFirstChild("CrateBurst") and #terrain:GetChildren() == 0, "something was left behind")
	end
end
-- Thanking for a purchase starts later, without a crate that lands or rattles. One that is skipped stops rattling.
table.clear(heard)
-- Fewer flashes: the best crate opens without its lightning and with less light, and still opens.
do
	input.PreferredInput, settings.ReducedMotionEnabled = rb.Enum.PreferredInput.KeyboardAndMouse, false
	local function opened(asked: boolean): (number, number)
		fewer = asked
		local burst = CrateBurst.build(rb.CFrame.new(50, 20, -70), 8, 12, rb.Color3.new(1, 0.2, 0.2), 1)
		local brightest = 0
		for frame = 0, 300 do
			burst.update(frame / 60)
			for _, item in terrain:GetDescendants() do
				if item:IsA("PointLight") then
					brightest = math.max(brightest, item.Brightness)
				end
			end
		end
		local parts = #world.CrateBurst:GetChildren()
		burst.destroy()
		fewer = false
		return parts, brightest
	end
	local parts, bright = opened(false)
	local softParts, soft = opened(true)
	assert(softParts < parts, "The lightning still flashes")
	assert(soft > 0 and soft < bright, `The light went from {bright} to {soft}`)
	table.clear(heard)
end

local thanks = CrateBurst.build(rb.CFrame.new(50, 20, -70), 8, 1, rb.Color3.new(1, 0.2, 0.2), 1)
for frame = 60, 90 do
	thanks.update(frame / 60)
end
thanks.destroy()
assert(table.concat(heard, " ") == "no CrateRattle", table.concat(heard, " "))
assert(most.Phone < most.PC and most.Still < most.PC, "a phone and less motion get fewer pieces")
print("ok: four strengths by rarity, shut until the burst, and over after 5 seconds")

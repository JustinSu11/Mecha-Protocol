--!strict
-- Justin approved four strengths on 2026-12-21: Junk to Street, Riot to Siege, Warlord to Meltdown, and Extinction to
-- Calamity. On 2026-12-26 he asked for quick openings with more effects: a crate slams down, strains and bursts, and the
-- real part comes out. That takes about 1 second for a common part and at most 5 for the best. Then he asked for a more
-- satisfying one: it knocks from inside, holds its breath, and the part slams into place.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local rb = require("@lune/roblox")
local Celebration = require("../src/shared/Celebration")
local FxImages = require("../src/shared/FxImages")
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

-- The rarer the part, the longer the show, and more of everything.
for at, group in GROUPS do
	local times = Celebration.time(group[1])
	assert(times.land > 0 and times.land < times.rattle and times.rattle < times.burst and times.burst < times.show)
	assert(times.show < times.ends - 0.7, "there is time to see the part and read its name")
	local before = GROUPS[at - 1]
	if before then
		assert(times.ends > Celebration.time(before[1]).ends, "a rarer part gets a longer show")
		local look, weaker = Celebration.look(group[1]) :: any, Celebration.look(before[1]) :: any
		for name, amount in look do
			assert(amount >= weaker[name], `{name} gets less with a rarer part`)
		end
	end
end
assert(Celebration.time(1).ends <= 1.5, "a common part takes about a second")
-- The server's alert waits until the crate is open, or it gives the part away.
assert(Crates.OPENING_TIME == 5 and Celebration.time(12).ends == 5, "the longest show takes 5 seconds")
for grade = 1, 12 do
	local times = Celebration.time(grade)
	assert(Celebration.height(times, 0) == 1 and Celebration.height(times, times.land) == 0, "it lands")
	assert(Celebration.hop(times, times.land) == 0 and Celebration.hop(times, times.land + 0.08) > 0.5, "it hops")
	assert(Celebration.hop(times, times.land + 0.2) == 0, "it stands again")
	assert(Celebration.charge(times, times.land) == 0 and Celebration.charge(times, times.burst) == 0)
	assert(Celebration.charge(times, times.burst - 0.01) > 0.9, "it strains the most right before the burst")
	local knocks = Celebration.look(grade).knocks
	assert(knocks == Celebration.strength(grade), "one knock more for each strength")
	for step = 0, 99 do
		local now = times.burst * step / 100
		local knocked = Celebration.knocked(times, knocks, now)
		assert(knocked.lid <= 0.2, "a knock lifts the lid a little, and it only opens at the burst")
		assert(Celebration.rise(now - times.burst) == 0, "the part stays inside until the burst")
	end
	-- The breath: right before the burst the crate stands still, shut and dark.
	local held = Celebration.knocked(times, knocks, times.burst - 0.021)
	assert(math.abs(held.tips) < 0.01 and held.light < 0.02, "it still rocks or shines right before the burst")
	assert(Celebration.breath(times, times.rattle) == 0 and Celebration.breath(times, times.burst - 0.02) == 1)
	if grade > 3 then
		assert(Celebration.breath(times, times.burst - 0.09) == 1, "the silence is too short to notice")
	end
	assert(
		Celebration.tone(times, times.last) == 0 and Celebration.tone(times, times.burst - 0.02) <= -0.2,
		"too bright"
	)
	local high, left = Celebration.blown(0.6)
	assert(high * high + left * left > 40 * 40, "the lid is out of sight within 0.6 seconds")
	assert(left > 30, "it flies to the side and doesn't hide the part")
	-- The hit: everything stands still for a moment at the burst, and has caught up when the part shows.
	local stood, before = 0, 0
	for step = 0, 5000 do
		local real = step / 1000
		local now = Celebration.clock(times, Celebration.strength(grade), real)
		assert(now >= before and now <= real + 0.0001, "the show runs backward or ahead")
		stood += if now == before and real > 0 then 1 else 0
		before = now
	end
	assert(stood >= 20 and stood <= 120, `it stands still for {stood} ms`)
	assert(Celebration.clock(times, Celebration.strength(grade), times.show) == times.show, "the name comes on time")
	-- The part stops spinning when it slams into place: from behind, past its place, and to rest.
	assert(math.abs(Celebration.spin(times, times.show)) < 0.001, "it faces the player when its name shows")
	assert(Celebration.punch(times, times.burst) > -0.01 and Celebration.punch(times, times.show) < -0.99)
	assert(Celebration.punch(times, times.show + 0.05) > 0.9, "it slams past its place")
	assert(Celebration.punch(times, times.show + 0.09) > 0.9, "it stays close for a moment, so the slam can be seen")
	local shine = Celebration.shine(grade, { 255, 60, 60 })
	for _, layer in shine.layers do
		-- In the first recording nobody saw the slam. Bursts drew its puffs 11 studs and more ahead of the part, and the
		-- view is only 15 studs away from it, or 10 when it is at its closest.
		if layer.kind == "Puffs" then
			assert(layer.layer ~= 2 and layer.layer ~= 3 and (layer.ahead or 0) <= -8, "the slam is behind the player")
		end
	end
	assert(math.abs(Celebration.punch(times, times.show + 0.75)) < 0.02, "then it stands still")
	assert(Celebration.glow(times, times.burst - 0.1) == 0 and Celebration.glow(times, times.show) == 1)
	assert(Celebration.glow(times, times.ends) == 0, "the light fades out")
	-- The name stands next to a bright shape first, and next to the part itself soon after.
	assert((Celebration.shape(times, times.show)) == 1 and (Celebration.shape(times, times.show + 0.06)) == 0)
	-- From then on the beam behind it is weaker than before, so the part stands out.
	assert(Celebration.column(times, times.burst) == 1 and Celebration.column(times, times.show) < 0.5)
	assert(math.abs(Celebration.rise(times.ends - times.burst) - 1) < 0.02, "the part came to rest")
	assert(Celebration.dim(grade, times, times.land) == 0, "the hangar is as bright as ever until the crate has landed")
	assert(Celebration.dim(grade, times, times.ends) == 0, "the hangar gets all of its light back")
	assert(
		Celebration.dim(grade, times, times.burst) <= 0.85 and Celebration.dim(grade, times, times.show) <= 0.7,
		"the hangar stays visible behind the show"
	)
	-- No near miss: the light is white, then turns once to the true grade and stays there.
	assert(Celebration.tint(times, times.rattle) == 0 and Celebration.tint(times, times.burst) == 1)
	local last = 0
	for step = 0, 300 do
		local tint = Celebration.tint(times, step / 60)
		assert(tint >= last and tint - last < 0.6, "the light only turns one way")
		last = tint
	end
	-- The knocks come faster and harder, and all of them before the burst.
	local beats = Celebration.beats(times, knocks)
	for at, beat in beats do
		assert(beat >= times.rattle and beat < times.burst, "a knock after the burst")
		if at > 1 then
			assert(Celebration.force(at, knocks) > Celebration.force(at - 1, knocks), "a weaker knock")
		end
		if at > 2 then
			assert(beat - beats[at - 1] < beats[at - 1] - beats[at - 2], "the knocks get slower")
		end
	end
	assert(Celebration.force(knocks, knocks) == 1, "the last knock is the hardest")
end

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
	local red = { 255, 60, 60 }
	for name, effect in
		{
			landing = Celebration.landing(grade),
			pulse = Celebration.pulse(red),
			knock = Celebration.knock(red, 1),
			shine = Celebration.shine(grade, red),
		}
	do
		assert(Vfx.puffs(effect, false) <= Vfx.MOST_PUFFS, `{name}: too many particles`)
		assert(Vfx.puffs(effect, true) <= Vfx.MOST_LIGHT_PUFFS, `{name}: too many particles for a phone`)
		local has: { [number]: boolean } = {}
		for _, layer in effect.layers do
			has[layer.layer] = true
		end
		for number = 1, #Vfx.LAYERS do
			assert(has[number] or effect.skipped[number], `{name}: layer {number} is missing`)
		end
	end
	local burst = Celebration.burst(grade, red, 1)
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
		-- The pad gives way under the crate, so its middle sinks. Its top stays half a stud above the deck, at 20, or the
		-- painted circle on the deck covers it, as in a recording. Everything else stays above the deck.
		local lowest = if part.Material == rb.Enum.Material.DiamondPlate then 20.5 - part.Size.Y / 2 else 19.9
		assert(poses[at].Position.Y >= lowest, `a {part.Name} sank into the deck`)
	end
end)
rb.implementMethod("Sound", "Play", function() end)
rb.implementMethod("ParticleEmitter", "Emit", function() end)
rb.implementMethod("Model", "GetExtentsSize", function(model)
	return model.PrimaryPart.Size
end)
-- How big the part from the crate is shown.
local scaled = 1
rb.implementMethod("Model", "ScaleTo", function(_, scale: number)
	scaled = scale
end)
local world = rb.Instance.new("Workspace")
local terrain = rb.Instance.new("Terrain")
terrain.Parent = world
-- The player looks at the pad from the front and a little from above.
world.CurrentCamera.CFrame = rb.CFrame.new(50, 40, -50)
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
	FxImages = FxImages,
	GameSound = GameSound,
	PartBlock = {
		create = function(id: string)
			local block = rb.Instance.new("Part")
			block.Name, block.Size = id, rb.Vector3.new(10, 12, 24)
			return block
		end,
	},
	-- The part has no effects of its own here.
	PartAuras = {
		dress = function()
			return false
		end,
	},
	ShowpiecePlayer = {
		dress = function()
			return false
		end,
	},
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
		"UDim2",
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
local function load(name: string): any
	return luau.load(fs.readFile(`src/client/{name}.luau`), { environment = environment, injectGlobals = true })()
end
local CrateBurst, CrateLight, CratePrize = load("CrateBurst"), load("CrateLight"), load("CratePrize")
local PAD, RED = rb.CFrame.new(50, 20, -70), rb.Color3.new(1, 0.2, 0.2)
local most: { [string]: number } = {}
for _, device in { "PC", "Phone", "Still" } do
	input.PreferredInput = if device == "Phone"
		then rb.Enum.PreferredInput.Touch
		else rb.Enum.PreferredInput.KeyboardAndMouse
	settings.ReducedMotionEnabled = device == "Still"
	for _, grade in { 1, 4, 7, 12 } do
		local times = Celebration.time(grade)
		local room = if device == "Phone" then 13 else 40
		shown = 0
		table.clear(heard)
		local burst = CrateBurst.build(PAD, 8, grade, RED, 1, times)
		local light = CrateLight.build(PAD, rb.Vector3.new(12, 9, 8), 7, 13, true, grade, RED, times)
		local prize =
			CratePrize.build("Any", PAD + rb.Vector3.yAxis * 4, PAD + rb.Vector3.yAxis * 13, room, grade, RED, 1, times)
		for frame = 0, 300 do
			local now = frame / 60
			burst.update(now)
			light.update(now, 46 * Celebration.height(times, now))
			prize.update(now)
			local part = world:FindFirstChild("CratePrize")
			assert((part ~= nil) == (now >= times.burst), "the part shows before the crate is open")
			if part and now > times.show + 0.5 then
				assert(not part:FindFirstChildOfClass("Highlight"), "the part stays a bright shape")
				local size = part.PrimaryPart.Size * scaled
				-- An upright phone is only about 13 studs wide there. The part turns, so its diagonal has to fit.
				local wide, across = math.min(room, 16), math.sqrt(size.X ^ 2 + size.Z ^ 2)
				assert(across <= wide + 0.01 and size.Y <= 9.01, "the part is too big for the view")
				assert(across > wide - 0.1 or size.Y > 8.9, "the part is smaller than it could be")
				-- The Null Lance once slammed into place with its end toward the player, so nobody saw what it was.
				local side = math.abs(part.PrimaryPart.CFrame.LookVector:Dot(rb.Vector3.xAxis))
				assert(side > 0.75 or now > times.ends, `a long part shows {side} of its length`)
				-- Its light is behind it for the player, never in front, and it is gone at the end.
				local eye = world.CurrentCamera.CFrame.Position
				for _, gui in terrain:GetDescendants() do
					if gui:IsA("BillboardGui") and gui.Enabled then
						local far = (gui.Parent.Position - eye).Magnitude
						assert(far > (part.PrimaryPart.CFrame.Position - eye).Magnitude + 2, "light covers the part")
						assert(now < times.ends, "the light behind the part stays on")
					end
				end
				-- And with the plain mount of a gun, which is on its left. The pad looks away from the player.
				assert(part.PrimaryPart.CFrame.RightVector.Z > 0, "a gun shows its mount")
			end
		end
		most[device] = #world.CrateBurst:GetChildren() + #terrain:GetChildren()
		-- Roblox moves the picture of a beam by its whole length every second unless told not to. The glow of the beam did, and
		-- pulsed.
		for _, beam in terrain:GetDescendants() do
			if beam:IsA("Beam") and beam.Texture == FxImages.Glow then
				assert(beam.TextureSpeed == 0, "the beam pulses")
			end
		end
		local knocks = Celebration.look(grade).knocks
		assert(shown == 4 + knocks, `landing, {knocks} knocks, breath, burst and part each show once, not {shown}`)
		local opens = { [1] = 1, [4] = 2, [7] = 3, [12] = 4 }
		assert(
			table.concat(heard, " ")
				== `CrateLand CrateRattle{opens[grade]} no CrateRattle{opens[grade]} CrateOpen{opens[grade]}`,
			table.concat(heard, " ")
		)
		burst.destroy()
		light.destroy()
		prize.destroy()
		-- Only the terrain and the camera stay.
		assert(#world:GetChildren() == 2 and #terrain:GetChildren() == 0, "something was left behind")
	end
end
-- A crate that is skipped before it bursts leaves nothing behind either, and stops rattling.
do
	input.PreferredInput, settings.ReducedMotionEnabled = rb.Enum.PreferredInput.KeyboardAndMouse, false
	table.clear(heard)
	local times = Celebration.time(12)
	local burst = CrateBurst.build(PAD, 8, 12, RED, 1, times)
	local light = CrateLight.build(PAD, rb.Vector3.new(12, 9, 8), 7, 13, true, 12, RED, times)
	local prize = CratePrize.build("Any", PAD, PAD, 30, 12, RED, 1, times)
	for frame = 0, 60 do
		burst.update(frame / 60)
		light.update(frame / 60, 0)
		prize.update(frame / 60)
	end
	burst.destroy()
	light.destroy()
	prize.destroy()
	assert(#world:GetChildren() == 2 and #terrain:GetChildren() == 0, "a skipped crate left something behind")
	assert(table.concat(heard, " ") == "CrateLand CrateRattle4 no CrateRattle4", table.concat(heard, " "))
end
-- In a recording a spark flew right past the view and covered a third of the screen as a flat red shape.
do
	local burst = CrateBurst.build(PAD, 8, 12, RED, 1, Celebration.time(12))
	local before = world.CurrentCamera.CFrame
	for frame = 100, 200 do
		burst.update(frame / 60)
		for _, spark in world.CrateBurst:GetChildren() do
			if spark.Name == "Spark" and spark.Transparency < 1 then
				-- The view goes to where a spark is.
				world.CurrentCamera.CFrame = spark.CFrame
				burst.update(frame / 60)
				assert(spark.Transparency == 1, "a spark covers the view")
				world.CurrentCamera.CFrame = before
				break
			end
		end
	end
	burst.destroy()
end
-- Fewer flashes: the best crate opens without its lightning and with less light, and still opens.
do
	local function opened(asked: boolean): (number, number)
		fewer = asked
		local burst = CrateBurst.build(PAD, 8, 12, RED, 1, Celebration.time(12))
		local brightest = 0
		for frame = 0, 300 do
			burst.update(frame / 60)
			for _, item in terrain:GetDescendants() do
				if item:IsA("PointLight") then
					brightest = math.max(brightest, item.Brightness)
				end
			end
		end
		local bolts = 0
		for _, item in terrain:GetDescendants() do
			bolts += if item.Name == "Bolt" then 1 else 0
		end
		burst.destroy()
		fewer = false
		return bolts, brightest
	end
	local bolts, bright = opened(false)
	local softBolts, soft = opened(true)
	assert(bolts > 0 and softBolts == 0, "The lightning still flashes")
	assert(soft > 0 and soft < bright, `The light went from {bright} to {soft}`)
end

-- Thanking for a purchase has no crate that lands or knocks.
table.clear(heard)
local thanks = CrateBurst.build(PAD, 8, 1, RED, 1, Celebration.thanks)
for frame = 0, 50 do
	thanks.update(frame / 60)
end
thanks.destroy()
assert(table.concat(heard, " ") == "no CrateRattle1", table.concat(heard, " "))
assert(most.Phone < most.PC and most.Still < most.PC, "a phone and less motion get fewer pieces")
print("ok: four strengths by rarity, shut until the burst, 1.4 to 5 seconds, and nothing left behind")

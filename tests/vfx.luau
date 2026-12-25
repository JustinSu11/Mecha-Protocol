-- Checks every effect in `Shared.Vfx` and `Shared.ShotFx` against the eight layers of AGENTS.md, the phone budget and the
-- game's colors, that every gun shoots and hits in a way that fits what it does, and that its shot and its hit fit
-- together.
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local Bubble = require("../src/shared/Bubble")
local Damage = require("../src/shared/Damage")
local Parts = require("../src/shared/Parts")
local FxImages = require("../src/shared/FxImages")
local Sets = require("../src/shared/Sets")
local ShotFx = require("../src/shared/ShotFx")
local Vfx = require("../src/shared/Vfx")

local KINDS = { Ball = true, Puffs = true, Ring = true, Line = true, Light = true }
-- The colors of the landing marks that tell friend from foe. No shape of an effect may look like either.
local OUTLINES = { friendly = { 70, 150, 255 }, hostile = { 255, 60, 50 } }

local function ends(layer: Vfx.Layer): number
	return layer.at + layer.lasts
end
local function brightness(color: { number }): number
	return 0.2126 * color[1] + 0.7152 * color[2] + 0.0722 * color[3]
end
local function apart(a: { number }, b: { number }): number
	return math.sqrt((a[1] - b[1]) ^ 2 + (a[2] - b[2]) ^ 2 + (a[3] - b[3]) ^ 2)
end

local function check(name: string, effect: Vfx.Effect)
	-- A layer can have several parts, such as the flash of a blast and the streak of light through it.
	local byNumber: { [number]: { Vfx.Layer } } = {}
	local last = 1
	for _, layer in effect.layers do
		assert(layer.layer >= last and layer.layer <= 8, `{name}: its layers are in order, 1 to 8`)
		last = layer.layer
		byNumber[layer.layer] = byNumber[layer.layer] or {}
		table.insert(byNumber[layer.layer], layer)
		assert(KINDS[layer.kind], `{name}: layer {layer.layer} is of no known kind`)
		assert(layer.at >= 0 and layer.lasts > 0, `{name}: layer {layer.layer} never shows`)
		assert(#layer.color == 3, `{name}: layer {layer.layer} has no color`)
		if layer.kind == "Puffs" then
			local isWhole = (layer.count or 0) > 0 and layer.puff ~= nil and layer.speed ~= nil
			assert(isWhole, `{name}: the puffs of layer {layer.layer} lack a count, a picture or a speed`)
		elseif layer.kind == "Ball" or layer.kind == "Ring" or layer.kind == "Line" then
			for side, color in OUTLINES do
				local isClear = apart(layer.color, color) > 100
				assert(isClear, `{name}: layer {layer.layer} could be taken for a {side} outline or mark`)
			end
		end
	end
	-- A layer is there, or the effect says why not. Never both, and never neither.
	for number, what in Vfx.LAYERS do
		local reason = effect.skipped[number]
		if byNumber[number] then
			assert(not reason, `{name}: it has a {what} and a reason to leave it out`)
		else
			assert(reason and #reason >= 20, `{name}: it has no {what}, and doesn't say why`)
		end
	end
	assert(
		byNumber[1] and byNumber[2] and byNumber[3] and byNumber[7],
		`{name}: it needs a core, body, dark copy and tail`
	)
	local core, body, tail = byNumber[1][1], byNumber[2][1], byNumber[7][#byNumber[7]]
	-- The core comes first and goes first, and the tail goes last, so the effect fades instead of popping off.
	for _, layer in effect.layers do
		assert(core.at <= layer.at and ends(core) <= ends(layer), `{name}: its core outlasts layer {layer.layer}`)
		assert(ends(tail) >= ends(layer), `{name}: layer {layer.layer} outlasts its tail`)
	end
	assert(tail.at >= ends(core), `{name}: its tail starts before the core is gone`)
	assert(ends(tail) == Vfx.length(effect))
	for _, dark in byNumber[3] do
		assert(brightness(dark.color) < brightness(body.color) / 2, `{name}: its dark copy isn't darker than its body`)
	end
	assert(core.light, `{name}: nothing of it is left on a phone`)
	for _, glow in byNumber[8] or {} do
		assert(glow.kind == "Light" and glow.at == core.at, `{name}: its light isn't timed to its core`)
		assert(glow.to <= 60, `{name}: Roblox lights reach 60 studs`)
	end
	assert(Vfx.puffs(effect, false) <= Vfx.MOST_PUFFS, `{name}: too many particles`)
	assert(Vfx.puffs(effect, true) <= Vfx.MOST_LIGHT_PUFFS, `{name}: too many particles for a phone`)
	-- One that plays many times a second has no light, because many of them show at once.
	assert(not (effect.often and byNumber[8] and name ~= "Mend"), `{name}: a light for every shot`)
end
local count = 0
for _, list in { Vfx.effects, ShotFx.muzzles, ShotFx.hits } do
	for name, effect in list do
		count += 1
		check(name, effect)
	end
end
assert(count == 25, "An effect was added or removed: update this test and docs/DESIGN.md")

-- Justin on 2026-12-25: "explosions should carry the sound / linger longer". The sound that he picked for an exploding
-- mech is loud for 1.35 seconds and heard for 3.1, so something of it still shows then, on every device.
for _, isLight in { false, true } do
	local lasts = 0
	for _, layer in ShotFx.hits.Wreck.layers do
		if layer.light or not isLight then
			lasts = math.max(lasts, ends(layer))
		end
	end
	assert(lasts >= 3.1, `An exploding mech is still heard when its smoke is gone, {lasts} seconds after the blast`)
end

-- Justin wants bright skies (2026-12-24). A picture that only adds light turns white in front of a cloud, so every one
-- mostly covers what is behind it.
for name, picture in Vfx.pictures do
	assert(picture.glow <= 0.5, `{name} disappears in front of a bright sky`)
end

-- A picture that isn't in Roblox shows nothing at all.
for name, picture in Vfx.pictures do
	for _, sheet in picture.sheets do
		assert(FxImages[sheet], `The picture {sheet} of {name} isn't uploaded`)
	end
end
assert(FxImages.Ring, "The ring of dust isn't uploaded")

-- With a shared limit, four jammed mechs each went dark for up to 1.25 seconds.
assert(not Vfx.effects.Jammed.often, "Every jammed mech shows its arcs, however many there are")

local function find(effect: Vfx.Effect, kind: Vfx.Kind): Vfx.Layer
	for _, layer in effect.layers do
		if layer.kind == kind then
			return layer
		end
	end
	error(`It has no {kind}`)
end
local emp = find(Vfx.effects.Emp, "Ring")
-- A small mech's dust spreads as far as a big one's.
local wreck = find(ShotFx.hits.Wreck, "Ring")
assert(wreck.fixed and wreck.to == 2 * 130, "The dust of a wreck always ends 130 studs out")
-- A ring that shows a reach grows with the effect.
assert(not find(ShotFx.hits.Burst, "Ring").fixed and not emp.fixed)
for _, layer in Vfx.effects.Emp.layers do
	if layer.layer == 2 or layer.layer == 3 then
		local isTimed = layer.at == emp.at and layer.lasts == emp.lasts
		assert(isTimed, "The shell of an EMP and its ring arrive together")
	end
end
-- A blink reads as a tear of energy: its line glows violet around the core, and its soot is only a short, thin tail
-- that is gone before the violet is. On 2026-12-20 two wide brown discs stayed after the violet was gone.
for _, name in { "BlinkOut", "BlinkIn" } do
	local byNumber: { [number]: Vfx.Layer } = {}
	for _, layer in Vfx.effects[name].layers do
		byNumber[layer.layer] = layer
	end
	local body, soot, tail = byNumber[2], byNumber[3], byNumber[7]
	assert(ends(soot) <= ends(body), `{name}: its soot outlasts the violet`)
	assert(soot.to <= body.from + body.to, `{name}: its soot is wider than the violet`)
	assert(tail.to <= soot.to * 1.5 and tail.lasts <= 1, `{name}: its tail is a cloud, not a thin tail`)
end
for _, layer in Vfx.effects.BlinkOut.layers do
	if layer.kind == "Line" then
		assert(layer.halo and apart(layer.halo, layer.color) > 100, "The line of a blink has no violet glow around it")
	end
end

-- A cloak going on gives the mech away for no longer than half a second: a skin that closes in, with nothing on the
-- ground. Going off it opens outward, and is brighter.
local on, off = Vfx.effects.CloakOn, Vfx.effects.CloakOff
assert(Vfx.length(on) <= 0.5 + 1e-9, "A cloak that goes on shows too long")
for _, each in { { on, false }, { off, true } } do
	local skin = each[1].layers[2]
	assert(skin.layer == 2 and skin.look == "ForceField" and (skin.to > skin.from) == each[2], "The skin goes wrong")
	for _, layer in each[1].layers do
		assert(layer.kind ~= "Ring", "A ring on the ground shows where a cloaking mech stands")
	end
end
assert(off.layers[1].to > on.layers[1].from and off.layers[1].to > on.layers[1].to, "Going off isn't brighter")

-- Every gun in the game fires, flies and hits in a way that fits what it does.
local function has(effect: Vfx.Effect, puff: string): boolean
	for _, layer in effect.layers do
		if layer.puff == puff then
			return true
		end
	end
	return false
end
local HITS = {
	Cannon = "Slug",
	MachineGun = "Hit",
	Scattergun = "Hit",
	Seeker = "Hit",
	Drone = "Hit",
	Flak = "Hit",
	Railgun = "Rail",
	Missile = "Missile",
	Fist = "Punch",
	Launcher = "Burst",
	Mortar = "Burst",
}
local guns = 0
for id, part in Parts.list do
	local gun, ability, kind = part.gun, part.ability, Parts.jobs[id]
	if gun and gun.mend then
		assert(not ShotFx.of(id, nil) and not ShotFx.hit(id, false), `{id}: a repair beam has its own look`)
	elseif gun then
		guns += 1
		local look = assert(ShotFx.of(id, nil), `{id}: its shots look like nothing`)
		local onSurface, scale = ShotFx.hit(id, false)
		local inAir, airScale = ShotFx.hit(id, true)
		assert(onSurface == HITS[kind], `{id}: a {kind} hits like a {onSurface}`)
		-- The widest burst is a mortar's with half again the 80 studs of the usual one, and an effect is 50 studs at scale 1.
		assert(look.hits[onSurface] and scale >= 0.5 and scale <= 1.5 * 80 / 50, `{id}: no such effect`)
		if gun.splash then
			-- The ring ends exactly where the damage does.
			local ring = find(look.hits.Burst, "Ring")
			assert(math.abs(ring.to * scale - 2 * gun.splash) < 0.01, `{id}: its ring isn't as wide as its damage`)
			assert(inAir == "AirBurst" and look.hits.AirBurst and airScale > 0, `{id}: a shell bursts in the air too`)
		else
			-- A short practice zone can end a flak shell in the air, so only the server knows whether it went off.
			assert(not inAir, `{id}: a shot shows where it lands, and nowhere else`)
		end
		if gun.flak then
			for _, isClear in { true, false } do
				local name, size = ShotFx.hit(id, isClear, true)
				assert(name == "AirBurst" and look.hits.AirBurst, `{id}: flak next to a mech in the air bursts`)
				assert(math.abs(size * 60 - gun.flak) < 0.01, `{id}: its cloud isn't as big as its damage`)
			end
		end
		-- A fist has no barrel. A railgun has a beam, and a missile or a lobbed shell has a body that flies.
		assert((look.muzzle == nil) == (gun.punch == true), `{id}: a gun flashes, a fist doesn't`)
		local hasBody = gun.fly or gun.lob or gun.punch or kind == "Railgun"
		assert((look.bolt == nil) == (hasBody ~= nil and hasBody ~= false), `{id}: its shot can't be seen, or twice`)
		-- Justin on 2026-12-22: a railgun is energy, "less explosiony".
		if kind == "Railgun" then
			assert(has(look.hits.Rail, "Arc") and not has(look.hits.Rail, "Blaze"), `{id}: it hits like a bomb`)
		end
		-- Grades 1 to 6 burn like fire, and only the higher ones have a color of their own (Justin, 2026-12-23). A player can
		-- pick another one for any part (Justin, 2026-12-22).
		if part.grade <= 6 then
			local r, g, b = table.unpack(look.glow)
			assert(r > g and g > b, `{id}: a plain gun has a special effect`)
		else
			local set = Sets.of[id].color
			local tallest, most = 1, 1
			for i = 2, 3 do
				tallest = if set[i] > set[tallest] then i else tallest
				most = if look.glow[i] > look.glow[most] then i else most
			end
			assert(look.glow[most] == look.glow[tallest], `{id}: it isn't in the color of its set`)
		end
		local green = assert(ShotFx.of(id, 10))
		assert(green.glow[2] > green.glow[1] and green.glow[2] > green.glow[3], `{id}: Toxic isn't green`)
		for _, colored in { look, green } do
			if colored.muzzle then
				check(`the muzzle of {id}`, colored.muzzle)
			end
			for name, effect in colored.hits do
				check(`{name} of {id}`, effect)
			end
		end
	end
	if ability and ability.name == "Emp" then
		local reach = emp.to * ability.far / 200
		assert(math.abs(reach - 2 * ability.far) < 0.01, `{id}: the ring of its EMP ends where its reach does`)
	end
end
assert(guns > 100, "The guns are gone")
local junk = Parts.list
-- The core of a hit grows with what the shot does.
local function core(id: string): number
	local name, scale = ShotFx.hit(id, false)
	return (ShotFx.of(id, nil) :: ShotFx.Look).hits[name :: string].layers[1].to * scale
end
assert(core("JunkMachineGun") < core("JunkFist") and core("JunkFist") < core("JunkCannon"))
assert(core("JunkCannon") < core("JunkRailgun") and core("JunkCannon") < core("GodCannon"))

-- A hit shows when the head of the shot gets there, never before. The server has dealt the damage by then, so it may
-- only be a moment.
for kind, bolt in ShotFx.bolts do
	for _, distance in { 1, 30, 200, 700, 2500, 5000 } do
		local flight = ShotFx.flight(`Junk{kind}`, distance)
		assert(flight >= 0 and flight <= 0.1, `{kind}: its hit at {distance} studs comes {flight} seconds late`)
		assert(
			math.abs(ShotFx.fly(bolt, distance, flight) - distance) < 0.01,
			`{kind}: it hits before its shot is there`
		)
		local before = 0
		for step = 0, 60 do
			local head, tail = ShotFx.fly(bolt, distance, step / 60)
			assert(tail >= 0 and tail <= head and head <= distance and head >= before, `{kind}: its shot jumps`)
			before = head
		end
		assert(select(2, ShotFx.fly(bolt, distance, 1)) == distance, `{kind}: its shot never ends`)
		assert(select(2, ShotFx.fly(bolt, distance, 0)) < distance, `{kind}: its shot never shows`)
	end
end
assert(ShotFx.flight("JunkMissile", 500) == 0 and ShotFx.flight("JunkRailgun", 500) == 0)

-- A kick with a plain foot is the usual clash. Harder ones throw more sparks, up to a point.
local _, kick = Damage.clash(junk.JunkLeg, junk.JunkFrame, 60, 0, 1, 1)
assert(math.abs(ShotFx.clash(kick) - 1) < 0.01, `A kick deals {kick}`)
assert(ShotFx.clash(5) < 1 and ShotFx.clash(300) > 1.5 and ShotFx.clash(1e4) == 2)

-- A shield ripples on its bubble, between the shooter and the part that was hit.
local Vector3 = roblox.Vector3
local middle: any = Vector3.new(10, 50, 0)
local width = Bubble.width(Vector3.new(40, 100, 60) :: any)
assert(width == 120)
local function entry(from: any, to: any): any
	return Bubble.entry(from, to, middle, width)
end
for degrees = 0, 350, 10 do
	local angle = math.rad(degrees)
	local from = middle + Vector3.new(math.cos(angle) * 700, 80, math.sin(angle) * 700)
	local part = middle + Vector3.new(15, -30, 10)
	local at = entry(from, part)
	assert(at and math.abs((at - middle).Magnitude - 60) < 1e-2, "The ripple isn't on the bubble")
	assert((at - from).Magnitude < (part - from).Magnitude, "The ripple is behind the part that was hit")
	assert((at - from).Unit:Dot((part - from).Unit) > 0.9999, "The ripple isn't on the line of the shot")
end
assert(entry(middle + Vector3.new(20, 0, 0), middle) == nil, "A shot from inside the bubble goes through no shield")
assert(entry(middle + Vector3.new(500, 0, 0), middle + Vector3.new(200, 0, 0)) == nil, "It ended in front of it")
assert(entry(middle + Vector3.new(500, 61, 0), middle + Vector3.new(-500, 61, 0)) == nil, "It flew over it")

-- A shot marks only what took its damage. One that uses up exactly the last of a shield still never touched the armor.
local function shows(soaked: number?): string
	local ripples, reaches = Bubble.shows(soaked)
	return (if ripples then "bubble " else "") .. (if reaches then "armor" else "")
end
assert(shows(1) == "bubble " and shows(0.4) == "bubble armor" and shows(0) == "armor")
assert(shows(0.1 + 0.2 + 0.7 - 1e-9) == "bubble ", "The rounding of a blast looks like a hit on the armor")
assert(shows(nil) == "bubble ", "A shot that does no damage, such as at a squadmate, goes no further than the bubble")

-- A missile flies on each device, so the server says when its damage got through a shield. A shield of 300 takes two
-- missiles of 140 whole, and the third breaks it with 20 left: that one shows on the armor too.
assert(Bubble.spills(140, 140) == nil, "A missile that the shield took whole showed on the armor")
assert(shows(Bubble.spills(140, 20)) == "bubble armor", "The missile that broke the shield didn't show on the armor")
assert(Bubble.spills(140, 0) == nil, "A missile into a mech without a shield needs no word from the server")
assert(Bubble.spills(0, 0) == nil, "A missile that did no damage showed on the armor")

-- The edge of a wave stays on the bubble while it grows, also on a bubble that is smaller than the wave.
for _, radius in { 12, 50, 110 } do
	local last = math.huge
	for wave = 0, 40 do
		local wide, high = Bubble.wave(radius, wave)
		assert(math.abs(math.sqrt(wide * wide + high * high) - radius) < 0.51, "The wave leaves the bubble")
		assert(high > 0 and high <= last and wide <= wave, "The wave jumps")
		last = high
	end
end

-- Justin ruled out camera shake. No effect here may move the view.
for _, file in
	{
		"Bursts",
		"Hits",
		"AbilityEffects",
		"Menders",
		"Shells",
		"Missiles",
		"Tracers",
		"Turrets",
		"GradeEffects",
	}
do
	local source = fs.readFile(`src/client/{file}.luau`)
	local movesView = string.find(source, "CameraShake", 1, true) or string.find(source, "[Cc]amera%.CFrame%s*[%+%*]?=")
	assert(not movesView, `{file} moves or shakes the view`)
end

print(`ok: {count} effects have their layers, fade out, fit a phone, and every one of {guns} guns gets the right one`)

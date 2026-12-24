-- Checks every effect in `Shared.Vfx` against the eight layers of AGENTS.md, the phone budget and the game's colors,
-- and that every gun's shot gets the effect that fits what it does.
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local Bubble = require("../src/shared/Bubble")
local Damage = require("../src/shared/Damage")
local Parts = require("../src/shared/Parts")
local RailFx = require("../src/shared/RailFx")
local Vfx = require("../src/shared/Vfx")

local KINDS = { Ball = true, Puffs = true, Ring = true, Line = true, Light = true }
-- The outlines and landing marks that tell friend from foe. No shape of an effect may look like either.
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
	local byNumber: { [number]: Vfx.Layer } = {}
	local last = 0
	for _, layer in effect.layers do
		assert(layer.layer > last and layer.layer <= 8, `{name}: its layers are in order, 1 to 8, each once`)
		last = layer.layer
		byNumber[layer.layer] = layer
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
	local core, body, dark, tail, glow = byNumber[1], byNumber[2], byNumber[3], byNumber[7], byNumber[8]
	assert(core and body and dark and tail, `{name}: every effect has a core, a body, a dark copy and a tail`)
	-- The core comes first and goes first, and the tail goes last, so the effect fades instead of popping off.
	for _, layer in effect.layers do
		assert(core.at <= layer.at and ends(core) <= ends(layer), `{name}: its core outlasts layer {layer.layer}`)
		assert(ends(tail) >= ends(layer), `{name}: layer {layer.layer} outlasts its tail`)
	end
	assert(tail.at >= ends(core), `{name}: its tail starts before the core is gone`)
	assert(ends(tail) == Vfx.length(effect))
	assert(brightness(dark.color) < brightness(body.color) / 2, `{name}: its dark copy isn't darker than its body`)
	assert(core.light, `{name}: nothing of it is left on a phone`)
	if glow then
		assert(glow.kind == "Light" and glow.at == core.at, `{name}: its light isn't timed to its core`)
		assert(glow.to <= 60, `{name}: Roblox lights reach 60 studs`)
	end
	assert(Vfx.puffs(effect, false) <= Vfx.MOST_PUFFS, `{name}: too many particles`)
	assert(Vfx.puffs(effect, true) <= Vfx.MOST_LIGHT_PUFFS, `{name}: too many particles for a phone`)
	-- One that plays many times a second has no light, because many of them show at once.
	assert(not (effect.often and glow and name ~= "Mend"), `{name}: a light for every shot`)
end
local count = 0
for name, effect in Vfx.effects do
	count += 1
	check(name, effect)
end
for id, look in RailFx.looks do
	check(`the burst of {id}`, look.burst)
end
-- With a shared limit, four jammed mechs each went dark for up to 1.25 seconds.
assert(not Vfx.effects.Jammed.often, "Every jammed mech shows its arcs, however many there are")
assert(count == 15, "An effect was added or removed: update this test and docs/DESIGN.md")

-- Every gun in the game gets an effect that fits what it does.
local function ring(name: string): Vfx.Layer
	for _, layer in Vfx.effects[name].layers do
		if layer.kind == "Ring" then
			return layer
		end
	end
	error(`{name} has no ring`)
end
-- A small mech's dust spreads as far as a big one's.
assert(ring("Wreck").fixed and ring("Wreck").to == 2 * 130, "The dust of a wreck always ends 130 studs out")
-- A ring that shows a reach grows with the effect.
assert(not ring("Burst").fixed and not ring("Emp").fixed)
for _, layer in Vfx.effects.Emp.layers do
	if layer.layer == 2 or layer.layer == 3 then
		local isTimed = layer.at == ring("Emp").at and layer.lasts == ring("Emp").lasts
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

local guns = 0
for id, part in Parts.list do
	local gun, ability = part.gun, part.ability
	if gun then
		guns += 1
		local onSurface, scale = Vfx.hit(gun, false)
		local inAir, airScale = Vfx.hit(gun, true)
		assert(onSurface == nil or Vfx.effects[onSurface], `{id}: no such effect`)
		assert(inAir == nil or Vfx.effects[inAir], `{id}: no such effect`)
		if gun.mend then
			assert(not onSurface and not inAir, `{id}: a repair beam shows no hit`)
		elseif gun.splash then
			-- The ring ends exactly where the damage does.
			assert(onSurface == "Burst" and math.abs(ring("Burst").to * scale - 2 * gun.splash) < 0.01, id)
			assert(inAir == "AirBurst" and airScale > 0, `{id}: a shell bursts in the air too`)
		elseif gun.flak then
			-- A short practice zone can end a shot in the air, so only the server knows whether it went off.
			assert(onSurface == "Hit" and inAir == nil, `{id}: flak that found nobody bursts`)
			for _, isClear in { true, false } do
				assert(Vfx.hit(gun, isClear, true) == "AirBurst", `{id}: flak next to a mech in the air bursts`)
			end
		else
			assert(onSurface and not inAir, `{id}: a shot shows where it lands, and nowhere else`)
			local isHeavy = gun.punch or (gun.cooldown >= 0.8 and not gun.pellets)
			assert((onSurface == "Slug") == isHeavy, `{id}: a slow, hard shot hits heavier than a fast one`)
			assert(scale >= 1 and scale <= 1.6, id)
		end
		local flash = Vfx.muzzle(gun)
		assert(flash >= 0.7 and flash <= 3, `{id}: its flash at the barrel is out of range`)
	end
	if ability and ability.name == "Emp" then
		local reach = ring("Emp").to * ability.far / 200
		assert(math.abs(reach - 2 * ability.far) < 0.01, `{id}: the ring of its EMP ends where its reach does`)
	end
end
assert(guns > 100, "The guns are gone")
local junk = Parts.list
assert(select(2, Vfx.hit(junk.JunkRailgun.gun, false)) > select(2, Vfx.hit(junk.JunkCannon.gun, false)))
assert(Vfx.muzzle(junk.JunkRailgun.gun) > Vfx.muzzle(junk.JunkCannon.gun))
assert(Vfx.muzzle(junk.JunkCannon.gun) > Vfx.muzzle(junk.JunkMachineGun.gun))
assert(Vfx.hit(junk.JunkFist.gun, false) == "Slug" and Vfx.hit(junk.JunkFist.gun, true) == nil)

-- A kick with a plain foot is the usual clash. Harder ones throw more sparks, up to a point.
local _, kick = Damage.clash(junk.JunkLeg, junk.JunkFrame, 60, 0, 1, 1)
assert(math.abs(Vfx.clash(kick) - 1) < 0.01, `A kick deals {kick}`)
assert(Vfx.clash(5) < 1 and Vfx.clash(300) > 1.5 and Vfx.clash(1e4) == 2)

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
for _, file in { "Bursts", "Hits", "AbilityEffects", "Menders", "Shells", "Missiles" } do
	local source = fs.readFile(`src/client/{file}.luau`)
	local movesView = string.find(source, "CameraShake", 1, true) or string.find(source, "[Cc]amera%.CFrame%s*[%+%*]?=")
	assert(not movesView, `{file} moves or shakes the view`)
end

print(`ok: {count} effects have their layers, fade out, fit a phone, and every one of {guns} guns gets the right one`)

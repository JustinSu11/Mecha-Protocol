-- Follows a lobbed shell with the real curve.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local Vector3 = roblox.Vector3
local Lob = luau.load(fs.readFile("src/shared/Lob.luau"), { environment = { Vector3 = Vector3 } })()

local from = Vector3.new(10, 60, -20)
for _, to in { Vector3.new(60, 0, 0), Vector3.new(900, 30, 400), Vector3.new(-2400, 120, 500), from } do
	assert((Lob.at(from, to, 0) - from).Magnitude < 1e-2 and (Lob.at(from, to, 1) - to).Magnitude < 1e-2)
	local top = -math.huge
	for step = 1, 99 do
		local at = Lob.at(from, to, step / 100)
		assert(at.Y > (from:Lerp(to, step / 100)).Y, "The shell dips under a straight line")
		top = math.max(top, at.Y)
	end
	-- It clears a 100-stud mech next to the gun, and stays under the dome.
	assert(top > 150 and top < 900, `The shell flies {top} studs high`)
	-- It comes down from above, so the mark is below it at the end.
	local last = to - Lob.at(from, to, 0.97)
	assert(-last.Y > 5 * Vector3.new(last.X, 0, last.Z).Magnitude, `It lands at a slant: {last}`)
end

-- It leaves along its pipe, and bends into the curve without a jump.
local pipe = Vector3.new(0, math.cos(math.rad(28)), -math.sin(math.rad(28)))
for _, to in { Vector3.new(60, 0, 0), Vector3.new(900, 30, 400), Vector3.new(-2400, 120, 500), from } do
	local before, heading = Lob.show(from, to, 0, pipe)
	assert((before - from).Magnitude < 1e-2 and heading:Dot(pipe) > 0.9999, "A shell starts sideways in its pipe")
	for step = 1, 2000 do
		local share = step / 2000
		local at, way = Lob.show(from, to, share, pipe)
		local real = Lob.at(from, to, share)
		local flown = (real - from).Magnitude
		assert(math.abs(way.Magnitude - 1) < 1e-3, "A shell points nowhere")
		-- One that lands where it was fired goes straight up and has to turn over at the top.
		assert(to == from or way:Dot(heading) > 0.98, "A shell turns at once")
		assert((at - before).Magnitude < 5, "A shell jumps")
		if share < 0.5 and flown < 5 then
			assert((at - from - pipe * flown).Magnitude < 1e-2 and way:Dot(pipe) > 0.9999, "A shell hits its pipe")
		elseif flown >= 24 or share > 0.5 then
			assert((at - real).Magnitude < 1e-2, "A shell never joins its curve")
		end
		before, heading = at, way
	end
end

-- Shells share a mark only if it tells a pilot the same about both.
local function warning(friendly: boolean, radius: number, x: number, landsAt: number)
	return { friendly = friendly, radius = radius, to = Vector3.new(x, 0, 0), landsAt = landsAt }
end
local first = warning(true, 50, 0, 2)
assert(Lob.isSame(first, warning(true, 50, 0.01, 2.001)), "One salvo shows one mark")
assert(not Lob.isSame(first, warning(false, 75, 0, 2.25)), "A friendly shell hides a hostile one that lands later")
assert(not Lob.isSame(first, warning(false, 50, 0, 2)), "A friendly shell hides a hostile one")
assert(not Lob.isSame(first, warning(true, 75, 0, 2)), "A small burst hides a wide one")
assert(not Lob.isSame(first, warning(true, 50, 5, 2)) and not Lob.isSame(first, warning(true, 50, 0, 2.25)))
-- The second shell of a salvo can land a moment later, and its mark has to be there until then.
local mark = { warning = first, landsAt = first.landsAt }
assert(Lob.join(mark, warning(true, 50, 0, 2.049)) and mark.landsAt == 2.049, "The mark goes before the last shell")
assert(Lob.join(mark, warning(true, 50, 0, 1.96)) and mark.landsAt == 2.049)
assert(not Lob.join(mark, warning(true, 50, 0, 2.09)) and mark.landsAt == 2.049, "Shells keep a mark up forever")

-- A mortar turns on a flat base, and its shell starts at the end of the pipe. Other guns still point up and down.
local CFrame = roblox.CFrame
local Parts = require("../src/shared/Parts")
local modules: { [string]: any } = {
	["./Aim"] = require("../src/shared/Aim"),
	["./Parts"] = Parts,
	["./Styles"] = require("../src/shared/Styles"),
}
local Barrel = luau.load(fs.readFile("src/shared/Barrel.luau"), {
	environment = {
		Vector3 = Vector3,
		CFrame = CFrame,
		require = function(module)
			return modules[module]
		end,
	},
})()
local stands = CFrame.new(40, 80, -15) * CFrame.Angles(0, 0.7, 0)
local joint: any = {
	IsA = function()
		return true
	end,
}
local function gun(id: string, hasModel: boolean): any
	return {
		Name = id,
		CFrame = stands,
		GetAttribute = function(_, name: string): number?
			return if name == "Reach" then 45 else nil
		end,
		FindFirstChild = function()
			return if hasModel then joint else nil
		end,
	}
end
local mortars = 0
for id, job in Parts.jobs do
	if job ~= "Mortar" then
		continue
	end
	mortars += if Parts.first[id] == id then 1 else 0
	local block, size = gun(id, true), Parts.list[id].size
	for _, away in { Vector3.new(0, 0, -900), Vector3.new(200, 300, -400), Vector3.new(-150, -70, -200) } do
		local target = stands * away
		local facing = Barrel.facing(block, target)
		assert((facing.UpVector - Vector3.yAxis).Magnitude < 1e-4, `The base of {id} tips`)
		local flat = Vector3.new(away.X, 0, away.Z).Unit
		assert((facing.LookVector - flat).Magnitude < 1e-3, `{id} doesn't turn toward its target`)
		local mouth = assert(Barrel.mouth(block, target), `{id} has no mouth`)
		local at = stands:PointToObjectSpace(mouth)
		assert(at.Y > 6 and at.Y < size[2] / 2, `The shell of {id} starts {at.Y} studs up`)
		local out = Vector3.new(at.X, 0, at.Z)
		local way = stands:VectorToObjectSpace(Barrel.pipe(block, target))
		assert((way - flat * math.sin(math.rad(28)) - Vector3.yAxis * math.cos(math.rad(28))).Magnitude < 1e-3)
		assert(out.Magnitude > 3 and out.Unit:Dot(flat) > 0.999, `The shell of {id} starts behind its pipe`)
	end
	assert(Barrel.facing(block, stands * Vector3.new(0, 50, 0)) == CFrame.identity, "Nothing to turn to straight above")
	assert(Barrel.mouth(gun(id, false), Vector3.zero) == nil, "A plain block has no pipe")
end
assert(mortars == 12, "Every grade has a mortar")
-- The model bounces with the mech's steps, so the shell comes out of the pipe where the model is.
local walking, spot = gun("JunkMortar", true), stands * Vector3.new(0, 0, -900)
local standing = assert(Barrel.mouth(walking, spot))
joint.Part0 = { CFrame = CFrame.new(0, 3, 0) * stands }
local bounced = assert(Barrel.mouth(walking, spot))
assert((bounced - standing - Vector3.new(0, 3, 0)).Magnitude < 1e-2, "The shell starts beside its pipe on a walk")
joint.Part0 = nil
assert(Barrel.isThin("SalvageMortar") and not Barrel.isThin("JunkMortar") and not Barrel.isThin("JunkCannon"))
local cannon = gun("JunkCannon", true)
local high = stands * Vector3.new(0, 300, -400)
assert(math.abs(Barrel.facing(cannon, high).LookVector.Y - 0.6) < 1e-3, "A cannon should point up at its target")
assert(Barrel.mouth(cannon, high) == nil)

-- A missile shows up in the tube closest to where it was fired, turned with the launcher.
local function tube(name: string, x: number, y: number)
	return {
		Name = name,
		Position = Vector3.new(x, y, -12),
		IsA = function()
			return true
		end,
	}
end
local skin: any = {
	PrimaryPart = {
		GetChildren = function()
			return { tube("Tube", 3, 1), tube("Tube", -3, 1), tube("Tube", 3, -4), tube("Other", 0, 0) }
		end,
	},
	IsA = function()
		return true
	end,
}
local launcher = gun("MilitaryMissile", true)
assert(Barrel.tube(gun("MilitaryMissile", false), high, high) == nil, "A plain block has no tubes")
launcher.FindFirstChild = function()
	return skin
end
for _, away in { Vector3.new(0, 0, -900), Vector3.new(300, 100, -800) } do
	local target = stands * away
	local turned = stands * Barrel.facing(launcher, target)
	local at = assert(Barrel.tube(launcher, target, turned * Vector3.new(-1, 0, -12)), "No tube was found")
	assert((at - turned * Vector3.new(-3, 1, -12)).Magnitude < 1e-2, `The missile starts at {at}`)
end
-- In Studio on 2026-12-22 the missiles of the remade launchers started up to 4 studs beside the missile that lies on them. Those
-- models have one missile, and mark its nose the way every gun marks its muzzle.
skin.PrimaryPart.GetChildren = function()
	return { tube("Muzzle", 1.6, 2.3), tube("Other", 0, 0) }
end
local nose =
	assert(Barrel.tube(launcher, stands * Vector3.new(0, 0, -900), high), "The nose of the missile wasn't found")
assert((stands:PointToObjectSpace(nose) - Vector3.new(1.6, 2.3, -12)).Magnitude < 1e-2, `The missile starts at {nose}`)
print("ok: a lobbed shell leaves its tube, flies over and comes down on its spot from above")

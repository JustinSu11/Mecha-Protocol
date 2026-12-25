-- Flies missiles at mechs that run, hide and blink, with the real flight. The world is a ball around the mech and a
-- wall.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Parts = require("../src/shared/Parts")

local Vector3 = roblox.Vector3
local FRAME, RADIUS = 1 / 60, 25
local mech: any, wall: number?
local world = {}
-- Hits the mech when the line comes close enough to it, or the wall, which stands across X at some distance.
function world.Raycast(_, from, ray, _)
	local way = ray.Unit
	local along = math.clamp((mech.at - from):Dot(way), 0, ray.Magnitude)
	if wall and from.X < wall and (from + ray).X >= wall then
		return { Position = from + ray * ((wall - from.X) / ray.X), wall = true }
	end
	local near = from + way * along
	return if (mech.at - near).Magnitude <= RADIUS then { Position = near, mech = true } else nil
end
local Homing = luau.load(fs.readFile("src/shared/Homing.luau"), {
	environment = { Vector3 = Vector3, workspace = world },
})()

local gun = Parts.list.JunkMissile.gun
assert(gun and gun.fly, "Missiles have to fly")
local range, speed = gun.range, gun.fly

-- Fires at a mech `away` that moves with this velocity. `each` runs every frame, with the seconds so far.
local function fire(away: any, velocity: any, each: ((number, any) -> ())?): (any, number)
	local root = { Position = away }
	mech = { at = away, Parent = "Mechs", PrimaryPart = root }
	function mech.IsA()
		return true
	end
	function mech.GetAttribute(self: any, name: string)
		return if name == "Cloaked" then self.cloaked else nil
	end
	local block: any = { Position = away, Parent = mech, GetAttribute = function() end }
	local flight = Homing.launch(Vector3.zero, away, range, speed, block)
	local time = 0
	while true do
		time += FRAME
		mech.at += velocity * FRAME
		block.Position, root.Position = mech.at, mech.at
		if each then
			each(time, block)
		end
		local isOver, hit = Homing.step(flight, FRAME, "params")
		if isOver then
			return hit, time
		end
		assert(time < 10, "A missile flies forever")
	end
end

-- It catches a mech that stands, crosses or climbs, and takes a visible moment to get there.
for _, velocity in { Vector3.zero, Vector3.new(0, 0, 110), Vector3.new(0, 60, -90), Vector3.new(-110, 0, 0) } do
	for _, distance in { 150, 600, 1500 } do
		local hit, time = fire(Vector3.new(distance, 0, 0), velocity)
		assert(hit and hit.mech, `It misses a mech at {distance} studs that moves with {velocity}`)
		assert(time > distance / speed * 0.6 and time < distance / speed * 1.5, `It takes {time} seconds`)
	end
end
-- Near the end of its reach, a mech can outrun it.
assert(fire(Vector3.new(2900, 0, 0), Vector3.new(110, 0, 0)) == nil, "Nobody can outrun a missile")
-- Cover that comes between them in time stops it.
wall = 500
local stopped = fire(Vector3.new(900, 0, 0), Vector3.zero)
assert(stopped and stopped.wall, "It flies through a wall")
wall = nil
-- A jump to the side right before it hits is too much for its turn.
local dodged = false
local result = fire(Vector3.new(700, 0, 0), Vector3.zero, function(time)
	if not dodged and time > 0.85 then
		dodged = true
		mech.at += Vector3.new(0, 0, 150)
	end
end)
assert(dodged and result == nil, "A blink doesn't shake it off")
-- It goes on to the mech when the part it chases breaks off, and straight ahead when the mech is gone.
local hit = fire(Vector3.new(800, 0, 0), Vector3.new(0, 0, 90), function(_, block)
	block.Parent = nil
	block.Position = Vector3.new(0, -500, 0)
end)
assert(hit and hit.mech, "It chases a part that broke off")
hit = fire(Vector3.new(800, 0, 0), Vector3.new(0, 0, 90), function()
	mech.Parent = nil
end)
assert(hit == nil, "It chases a mech that is gone")

-- A mech that cloaks is lost: the missile flies on straight, also when the mech can be seen again a moment later.
for _, seenAgain in { math.huge, 0.5 } do
	local ended: any = nil
	hit = fire(Vector3.new(800, 0, 0), Vector3.new(0, 0, 90), function(time, block)
		mech.cloaked = time < seenAgain
		ended = block
	end)
	assert(hit == nil and ended, `A missile followed a cloaked mech, seen again after {seenAgain} s`)
end
-- One that cloaked right before it was hit is still hit by what flies at where it is.
hit = fire(Vector3.new(400, 0, 0), Vector3.zero, function()
	mech.cloaked = true
end)
assert(hit and hit.mech, "A cloak stops a missile that was already on its way there")

-- It never turns faster than it may, also when the target is right behind it.
for _, to in { Vector3.zAxis, -Vector3.xAxis, Vector3.new(-1, 0.01, 0), Vector3.yAxis } do
	local turned = Homing.turn(Vector3.xAxis, to, 10)
	local angle = math.deg(math.acos(math.clamp(turned:Dot(Vector3.xAxis), -1, 1)))
	assert(math.abs(angle - 10) < 0.1 and math.abs(turned.Magnitude - 1) < 1e-3, `It turns {angle} degrees`)
end
for id, part in Parts.list do
	assert((part.gun ~= nil and part.gun.fly ~= nil) == (Parts.jobs[id] == "Missile"), id)
end
assert(Homing.beside(0) == 1 and Homing.beside(4) == 1, "A missile moves sideways while it is in its tube")
assert(Homing.beside(14) == 0.5 and Homing.beside(24) == 0 and Homing.beside(900) == 0)
-- The launcher stops at its limit, but the missile already aims past it. It still leaves its tube straight.
local out, way = Vector3.new(0, 0, -1), Vector3.new(-math.sin(0.21), 0, -math.cos(0.21))
local tube = Vector3.new(4, 2, -12)
local before: any = nil
for step = 0, 240 do
	local flown = step / 8
	local at = Vector3.new(0, 0, -12) + way * flown
	local shown, heading = Homing.shown(at, way, flown, tube, out)
	if flown <= 4 then
		assert((shown - tube - out * flown).Magnitude < 1e-3 and heading:Dot(out) > 0.99999, "A missile hits its tube")
	elseif flown >= 24 then
		assert((shown - at).Magnitude < 1e-3 and heading:Dot(way) > 0.99999, "A missile never joins its flight")
	end
	assert(before == nil or (shown - before).Magnitude < 0.5, "A missile jumps")
	before = shown
end
print("ok: missiles catch moving mechs, and cover, a blink, a cloak or a long run shakes them off")

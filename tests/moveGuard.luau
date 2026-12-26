--!strict
-- The real MoveGuard against pilots' devices that play fair and ones that cheat. The game's services are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local SpeedLimit = require("../src/server/SpeedLimit")
local DomeShape = require("../src/server/DomeShape")
local Arenas = require("../src/shared/Arenas")
local Climb = require("../src/shared/Climb")
local Flight = require("../src/shared/Flight")
local Parts = require("../src/shared/Parts")
local Steering = require("../src/shared/Steering")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local FRAME = 1 / 60
-- DESIGN.md: a mech with little grip brakes with 40% of the usual force, so from 238 studs a second it slides about 190
-- studs. That makes the usual force 238^2 / (2 * 190) / 0.4, about 375 studs a second each second.
local USUAL_BRAKING = 375

-- Whether there is ground under every mech, and the other mechs near the one that asks.
local onGround = true
local nearby: { any } = {}

local function typeOf(value: any): string
	return if type(value) == "userdata" then "Vector3" elseif type(value) == "table" then "Instance" else type(value)
end

-- What the ground is part of: no mech.
local GROUND = {
	FindFirstAncestorWhichIsA = function() end,
}
local raycasts = {
	Gravity = 196.2,
	Blockcast = function(_, start: any): any
		return if onGround
			then { Position = start.Position - Vector3.yAxis * 16, Distance = 16, Instance = GROUND }
			else nil
	end,
	Raycast = function(_, from: any): any
		return if onGround then { Position = from - Vector3.yAxis * 16, Instance = GROUND } else nil
	end,
	GetPartBoundsInBox = function(): { any }
		local parts = {}
		for _, other in nearby do
			table.insert(parts, { Parent = other })
		end
		return parts
	end,
}
local params = {
	new = function()
		return {}
	end,
}

local driveModules: { [string]: any } = {
	["./Climb"] = Climb,
	["./Flight"] = Flight,
	["./Pace"] = require("../src/shared/Pace"),
	["./Parts"] = Parts,
	["./Steering"] = Steering,
	["./Tipping"] = luau.load(fs.readFile("src/shared/Tipping.luau"), {
		environment = {
			Vector3 = Vector3,
			CFrame = CFrame,
			require = function()
				return require("../src/shared/Pace")
			end,
		},
	})(),
}
local MechDrive = luau.load(fs.readFile("src/shared/MechDrive.luau"), {
	environment = {
		require = function(name: string)
			return assert(driveModules[name], name)
		end,
		typeof = typeOf,
		workspace = raycasts,
		RaycastParams = params,
		Enum = { RaycastFilterType = { Exclude = 1 } },
		CFrame = CFrame,
		Vector3 = Vector3,
	},
})()

-- The real domes, over a small arena in the middle of the map and the hangar's yard beside it.
local yard = roblox.Instance.new("Model")
yard:SetAttribute("ArenaApothem", 3000)
yard:SetAttribute("HangarMiddle", Vector3.new(0, 0, 7500))
local ring = roblox.Instance.new("Model")
ring.Name, ring.Parent = "HangarRing", yard
ring:SetAttribute("YardRadius", 3202)
ring:SetAttribute("YardHeight", 1600)
roblox.implementMethod("Model", "GetPivot", function()
	return CFrame.new()
end)
local Dome = luau.load(fs.readFile("src/server/Dome.luau"), {
	environment = {
		require = function(name: string)
			return if name == "Arenas" then Arenas elseif name == "Flight" then Flight else DomeShape
		end,
		script = { Parent = { DomeShape = "DomeShape" } },
		game = {
			GetService = function()
				return { Shared = { Arenas = "Arenas", Flight = "Flight" } }
			end,
		},
		typeof = roblox.typeof or typeof,
		Instance = roblox.Instance,
		CFrame = CFrame,
		Vector3 = Vector3,
		Color3 = roblox.Color3,
		Enum = roblox.Enum,
	},
})()
Dome.build(yard)

local heartbeat: (number) -> ()
local modules: { [string]: any } = {
	Flight = Flight,
	MechDrive = MechDrive,
	Dome = Dome,
	RamSpeed = require("../src/server/RamSpeed"),
	SpeedLimit = SpeedLimit,
}
local MoveGuard = luau.load(fs.readFile("src/server/MoveGuard.luau"), {
	environment = {
		require = function(name: string)
			return assert(modules[name], name)
		end,
		script = { Parent = { Dome = "Dome", RamSpeed = "RamSpeed", SpeedLimit = "SpeedLimit" } },
		game = {
			GetService = function(_, name: string): any
				if name == "RunService" then
					return {
						Heartbeat = {
							Connect = function(_, beat)
								heartbeat = beat
							end,
						},
					}
				end
				return { Shared = { Flight = "Flight", MechDrive = "MechDrive" } }
			end,
		},
		typeof = typeOf,
		workspace = raycasts,
		OverlapParams = params,
		Enum = { RaycastFilterType = { Exclude = 1 } },
		Vector3 = Vector3,
	},
})()

-- A mech the server watches, with the attributes its parts give it, and its pilot's device.
local function pilot(speed: number, hold: number?, push: number?)
	local attributes: { [string]: any } = {
		Speed = speed,
		SkateSpeed = 0,
		PushAhead = push or 0,
		Hold = hold or 1,
		SkateHold = 0,
		Heft = 1,
		Height = 15,
		HoverGap = 0,
		AirSpeed = 0,
		FeetLow = Vector3.new(-10, -15, -10),
		FeetHigh = Vector3.new(10, 0, 10),
	}
	local root = {
		Position = Vector3.new(0, 16, 0),
		CFrame = CFrame.new(0, 16, 0),
		AssemblyLinearVelocity = Vector3.zero,
	}
	local mech = {
		Parent = true,
		PrimaryPart = root,
		GetAttribute = function(_, name: string)
			return attributes[name]
		end,
		GetPivot = function()
			return root.CFrame
		end,
		GetBoundingBox = function()
			return root.CFrame, Vector3.new(20, 30, 20)
		end,
		IsA = function(_, class: string)
			return class == "Model"
		end,
		PivotTo = function() end,
	}
	local self = { mech = mech, attributes = attributes, root = root, putBack = 0, gone = 0 }
	mech.PivotTo = function(_, frame: any)
		self.putBack += 1
		root.Position, root.CFrame = frame.Position, frame
	end
	MoveGuard.watch(mech)
	-- The device moves the mech `along` and `up` studs a second for one frame.
	function self.move(along: number, up: number?)
		root.Position += Vector3.new(along, up or 0, 0) * FRAME
		root.CFrame = CFrame.new(root.Position)
		heartbeat(FRAME)
	end
	function self.drive(along: number, seconds: number, up: number?)
		for _ = 1, math.round(seconds / FRAME) do
			self.move(along, up)
		end
	end
	-- An honest device after its parts broke: it hears of it a moment later, then brakes. `speed` is how fast it goes now.
	function self.brake(speed: number, to: number, hold: number, lag: number)
		self.drive(speed, lag)
		while speed > to do
			speed = math.max(to, speed - USUAL_BRAKING * hold * FRAME)
			self.move(speed)
		end
		self.drive(to, 2)
	end
	-- How far it got.
	function self.x(): number
		return root.Position.X
	end
	return self
end

-- Wheels drive 275 studs a second. All of them are shot off at full speed, so the mech has nothing left to move with.
for _, lag in { 0.1, 0.4 } do
	local car = pilot(275)
	car.drive(275, 3)
	car.attributes.Speed = 0
	car.brake(275, 0, 1, lag)
	assert(car.putBack == 0, `Lost wheels: put back {car.putBack} times`)
end

-- A floating mech brakes with 40% of the force. This one goes 238 studs a second, loses most of its parts and is slow now.
local hover = pilot(238, 0.4)
hover.drive(238, 3)
hover.attributes.Speed = 24
hover.brake(238, 24, 0.4, 0.2)
assert(hover.putBack == 0, `Lost its parts at full speed: put back {hover.putBack} times`)

-- A thruster that pushed it along breaks off.
local thrust = pilot(150, 1, 150)
thrust.drive(300, 3)
thrust.attributes.PushAhead = 0
thrust.brake(300, 150, 1, 0.2)
assert(thrust.putBack == 0, `Lost a thruster: put back {thrust.putBack} times`)

-- In the air nothing brakes. It keeps its speed until it lands.
local jumper = pilot(275)
jumper.drive(275, 3)
onGround = false
jumper.attributes.Speed = 0
jumper.drive(275, 1, 20)
jumper.drive(275, 1.5, -40)
onGround = true
jumper.brake(275, 0, 1, 0)
assert(jumper.putBack == 0, `Lost wheels in the air: put back {jumper.putBack} times`)

-- DESIGN.md: a mech that lost every movement part is stuck but still able to shoot. Another one rams it, again and again,
-- and then a heavy one pushes it along for a while. None of that is cheating.
local stuck = pilot(0)
stuck.drive(0, 3)
local rammer = pilot(150)
nearby = { rammer.mech }
for _ = 1, 16 do
	stuck.drive(150, 0.1)
	stuck.drive(0, 0.4)
end
stuck.drive(100, 5)
assert(stuck.putBack == 0, `Shoved while stuck: put back {stuck.putBack} times`)
nearby = {}

-- It gets knocked over now and then, which moves it a few studs, all match long.
local rocked = pilot(0)
for _ = 1, 60 do
	rocked.drive(30, 0.2)
	rocked.drive(0, 5)
end
assert(rocked.putBack == 0, `Nudged while stuck: put back {rocked.putBack} times`)

-- It drops off a ledge and slides down a steep side.
local slider = pilot(0)
slider.drive(0, 3)
onGround = false
slider.drive(80, 2, -90)
onGround = true
slider.drive(0, 2)
assert(slider.putBack == 0, `Slid down while stuck: put back {slider.putBack} times`)

-- A hole in the map: it falls out of the arena and lands back where it last stood, once and not again and again.
local fallen = pilot(60)
fallen.attributes.InMatch = true
fallen.drive(60, 3)
local edge = fallen.root.Position
onGround = false
for _ = 1, 600 do
	fallen.move(0, -90)
	if fallen.putBack > 0 then
		break
	end
end
onGround = true
fallen.drive(0, 3)
assert(fallen.putBack == 1, `Fell through the ground: put back {fallen.putBack} times`)
local place = fallen.root.Position
assert(place.Y == edge.Y and math.abs(place.X - edge.X) < 20, `Fell through the ground at {edge} and is at {place} now`)

-- Justin asked on 2026-12-24 how flying mechs are kept in the hangar's yard. One that gets past the dome there anyway goes back
-- under it, and one that falls through the floor goes back to where it stood. A map without a yard has neither.
local function leavesYard(speed: number, climbs: number): any
	local flyer = pilot(60)
	flyer.root.CFrame = CFrame.new(0, 16, 7500)
	flyer.root.Position = flyer.root.CFrame.Position
	MoveGuard.watch(flyer.mech)
	flyer.drive(0, 1)
	onGround = false
	flyer.drive(speed, 60, climbs)
	onGround = true
	return flyer
end
assert(leavesYard(0, 55).root.Position.Y > 1800, "A mech is kept under a dome that isn't there")
Dome.coverYard(yard)
local flyer = leavesYard(0, 55)
assert(
	flyer.putBack > 0 and flyer.root.Position.Y < 1600 + 60 + 55,
	`It flew out of the yard, up to {flyer.root.Position.Y}`
)
local lost = leavesYard(0, -90)
assert(lost.root.Position.Y > -500, `It fell out of the yard, down to {lost.root.Position.Y}`)

-- No mech flies higher than 1,800 studs over the arena's floor, here at 0. One in a match that climbs more than 100 studs
-- over that is put back, and one at the top or just over it isn't. The feet of these mechs are 15 studs under their
-- middle, and they climb no faster than a mech may.
for _, high in { 1800, 1895, 1960 } do
	local climber = pilot(60)
	climber.attributes.InMatch = true
	climber.root.Position = Vector3.new(0, 1740 + 15, 0)
	climber.root.CFrame = CFrame.new(climber.root.Position)
	-- The guard starts watching where it is now.
	MoveGuard.pause(climber.mech)
	MoveGuard.watch(climber.mech)
	onGround = false
	climber.drive(0, (high - 1740) / 50, 50)
	climber.drive(0, 3)
	onGround = true
	local feet = climber.root.Position.Y - 15
	if high <= 1900 then
		assert(climber.putBack == 0, `With its feet {high} studs up it was put back {climber.putBack} times`)
	else
		assert(climber.putBack > 0 and feet <= 1901, `A mech that climbed to {high} studs is at {feet}`)
	end
end

-- Thrusters fire by themselves on the side the pilot steers to, so whatever the strongest side adds is fair at any time.
for _, side in { "PushAhead", "PushBack", "PushLeft", "PushRight" } do
	local pushed = pilot(150)
	pushed.attributes[side] = 75
	pushed.drive(225, 60)
	assert(pushed.putBack == 0, `{side}: put back {pushed.putBack} times`)
end

-- Cheating. A whole mech gains nothing from any of this.
local hack = pilot(150)
hack.drive(300, 2)
assert(hack.putBack > 0, "Twice the top speed is still caught")
-- Justin on 2026-12-25: "However robocraft does it", so there is no sprint anymore. Nobody gets 40% more for long.
local sprinter = pilot(150)
sprinter.drive(150 * 1.4, 60)
assert(sprinter.putBack > 0, "A mech without thrusters sprints")

-- How far a device gets that goes on at full speed after its wheels are gone, on the ground and hovering.
local function carriesOn(airborne: boolean): number
	local cheat = pilot(275)
	cheat.drive(275, 3)
	local from = cheat.x()
	cheat.attributes.Speed = 0
	onGround = not airborne
	cheat.drive(275, 60)
	onGround = true
	return cheat.x() - from
end
local ground, air = carriesOn(false), carriesOn(true)
-- Under 3 seconds of driving on the ground, and under 8 in the air, in a whole minute.
assert(ground < 3 * 275, `A cheater drove {ground} studs on without wheels`)
assert(air < 8 * 275, `A cheater flew {air} studs on without wheels`)

-- Losing a pad every half second, on the way to 24 studs a second, gives no more than losing them all at once.
local shedding = pilot(238, 0.4)
shedding.drive(238, 3)
local from = shedding.x()
onGround = false
for _, speed in { 200, 163, 125, 88, 50, 24 } do
	shedding.attributes.Speed = speed
	shedding.drive(238, 0.5)
end
shedding.drive(238, 30)
onGround = true
local shed = shedding.x() - from
assert(shed < 24 * 33 * 1.5 + 8 * 238, `A cheater who kept losing parts got {shed} studs`)

-- A stuck mech alone only crawls, also while its device bobs it up and down as if it were sliding.
local crawler = pilot(0)
crawler.drive(0, 3)
from = crawler.x()
for _ = 1, 30 do
	crawler.drive(275, 1, 50)
	crawler.drive(275, 1, -50)
end
assert(crawler.x() - from < 500, `A stuck cheater got {crawler.x() - from} studs in a minute`)
-- A mech on wings goes 288 studs a second in the air while its legs only walk at 150 (Justin, 2026-12-24: rotors and
-- wings come in). The server lets it, and puts back one that goes that fast with nothing that flies.
local winged = pilot(150)
winged.attributes.AirSpeed = 288
winged.drive(288, 5)
assert(winged.putBack == 0, `Flying at 288 studs a second: put back {winged.putBack} times`)
local walker = pilot(150)
walker.drive(288, 5)
assert(walker.putBack > 0, "A walker at 288 studs a second wasn't put back")

-- A mech on nothing but wings loses them high over the arena, at 288 studs a second. Nothing brakes it in the
-- air, and the fall from 1,800 studs takes over 9 seconds, at gravity up to the fastest a mech falls, 200 studs a second.
do
	local glider = pilot(0)
	glider.attributes.InMatch = true
	glider.attributes.AirSpeed = 288
	glider.root.Position = Vector3.new(-1500, 1700, 0)
	glider.root.CFrame = CFrame.new(glider.root.Position)
	MoveGuard.pause(glider.mech)
	MoveGuard.watch(glider.mech)
	onGround = false
	glider.drive(288, 2)
	glider.attributes.AirSpeed = 0
	local falls = 0
	while glider.root.Position.Y > 16 and glider.putBack == 0 do
		falls = math.min(falls + 196.2 * FRAME, 200)
		glider.move(288, -falls)
	end
	onGround = true
	assert(glider.putBack == 0, `Lost its wings high up: put back {glider.putBack} times`)
	glider.brake(288, 0, 1, 0)
	assert(glider.putBack == 0, `Landed after losing its wings: put back {glider.putBack} times`)
end

print(
	`ok: lost wheels, pads and thrusters, the air, shoves and slides; cheats get {math.round(ground)} studs, {math.round(
		air
	)} in the air, {math.round(shed)} while shedding`
)

--!strict
-- When the sounds of a mech and of a match play. The client's own code runs here on stand-ins for Roblox's objects.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local GameSound = require("../src/shared/GameSound")
local Levels = require("../src/shared/Levels")
local Loading = require("../src/shared/Loading")
local Parts = require("../src/shared/Parts")
local Vector3 = roblox.Vector3

-- The time that the server gives everybody.
local serverNow = 100
-- A sound without a file yet.
local missing: string? = nil

local environment = setmetatable({ Color3 = roblox.Color3, Vector3 = Vector3 }, { __index = getfenv() })
local IndoorLight = luau.load(fs.readFile("src/shared/IndoorLight.luau"), { environment = environment })()

local function signal(): any
	local new: any = { runs = {} }
	function new.Connect(_, run)
		new.runs[run] = true
		return {
			Disconnect = function()
				new.runs[run] = nil
			end,
		}
	end
	function new.fire(...)
		for run in table.clone(new.runs) do
			coroutine.wrap(run)(...)
		end
	end
	return new
end
local function object(name: string, class: string, attributes: { [string]: any }?): any
	local new: any = { Name = name, Parent = true, children = {}, signals = {}, values = attributes or {} }
	new.ChildAdded, new.ChildRemoved = signal(), signal()
	function new.IsA(_, asked)
		return asked == class
	end
	function new.GetAttribute(_, key)
		return new.values[key]
	end
	function new.GetAttributeChangedSignal(_, key)
		new.signals[key] = new.signals[key] or signal()
		return new.signals[key]
	end
	function new.set(key, value)
		if new.values[key] ~= value then
			new.values[key] = value
			if new.signals[key] then
				new.signals[key].fire()
			end
		end
	end
	function new.FindFirstChild(_, asked)
		return new.children[asked]
	end
	function new.WaitForChild(_, asked)
		return new.children[asked]
	end
	function new.GetChildren()
		local list = {}
		for _, child in new.children do
			table.insert(list, child)
		end
		return list
	end
	return new
end

local clock = 0
local waiting: { { at: number, thread: thread } } = {}
local heard: { string } = {}
local kept: { [string]: number } = {}
local hear: ((any, any) -> ())? = nil
local beat = signal()
local grounded, skating = true, false
local isBuilding, stage = false, {}
local player: any = object("7", "Player")
player.UserId = 7
local mechs = object("Mechs", "Folder")
local yard = object("SoloYard", "Model", { ArenaApothem = 1000, Middle = Vector3.zero })
local state = object("MatchState", "Folder", { Phase = "Break" })
local camera = { CFrame = { Position = Vector3.new(0, 50, 0) }, Focus = { Position = Vector3.new(0, 50, 0) } }

local modules: { [string]: any } = {
	GameSound = GameSound,
	IndoorLight = IndoorLight,
	Levels = Levels,
	Loading = Loading,
	Parts = Parts,
	MechDrive = {
		isSkating = function()
			return skating
		end,
	},
	Walk = {
		stands = function()
			return grounded
		end,
	},
	WorkingParts = {
		of = function(mech)
			return mech.blocks
		end,
	},
	Nearby = {
		animate = function(run)
			hear = run
		end,
	},
	GameSounds = {
		has = function(name)
			return name ~= missing
		end,
		play = function(name)
			assert(GameSound.list[name], name)
			table.insert(heard, name)
			return true
		end,
		keep = function(name, _, _, share)
			assert(GameSound.list[name].loops, name)
			kept[name] = share or 1
		end,
	},
}
local function start(name: string)
	local shared = {
		WaitForChild = function(_, module)
			return module
		end,
	}
	local services: { [string]: any } = {
		Players = { LocalPlayer = player },
		ReplicatedStorage = {
			WaitForChild = function(_, child)
				return if child == "Shared" then shared else state
			end,
		},
		RunService = { Heartbeat = beat },
	}
	luau.load(fs.readFile(`src/client/{name}.luau`), {
		injectGlobals = true,
		environment = {
			game = {
				GetService = function(_, service)
					return services[service]
				end,
			},
			script = { Parent = shared },
			require = function(module)
				return modules[module]
			end,
			workspace = {
				CurrentCamera = camera,
				GetServerTimeNow = function()
					return serverNow
				end,
				FindFirstChild = function(_, child)
					return if child == "BuilderStage" and isBuilding then stage else nil
				end,
				WaitForChild = function(_, child)
					return if child == "Mechs" then mechs else yard
				end,
			},
			Vector3 = Vector3,
			Random = {
				new = function()
					return {
						NextNumber = function(_, from)
							return from
						end,
					}
				end,
			},
			os = {
				clock = function()
					return clock
				end,
			},
			task = {
				wait = function(seconds)
					table.insert(waiting, { at = clock + seconds, thread = coroutine.running() })
					coroutine.yield()
				end,
			},
		},
	})().start()
end
-- Everything that was heard since the last time, in order.
local function said(): string
	local all = table.concat(heard, " ")
	table.clear(heard)
	return all
end
local function pass(seconds: number)
	for _ = 1, math.ceil(seconds * 10 - 1e-6) do
		clock += 0.1
		table.clear(kept)
		beat.fire(0.1)
		for index = #waiting, 1, -1 do
			if waiting[index].at <= clock + 1e-6 then
				coroutine.resume(table.remove(waiting, index).thread)
			end
		end
	end
end

start("MechSounds")
local function mech(name: string, parts: { string }, attributes: { [string]: any }): (any, any)
	local new = object(name, "Model", attributes)
	local root = { Position = Vector3.new(5, 0, 0), AssemblyLinearVelocity = Vector3.zero, Anchored = false }
	new.PrimaryPart, new.blocks = root, {}
	for _, id in parts do
		local block = object(id, "BasePart")
		block.Position = root.Position
		new.children[id] = block
		table.insert(new.blocks, block)
	end
	mechs.children[name] = new
	mechs.ChildAdded.fire(new)
	return new, root
end
local function leave(gone: any)
	gone.Parent, gone.PrimaryPart = nil, nil
	mechs.children[gone.Name] = nil
	mechs.ChildRemoved.fire(gone)
end
local function look(at: any)
	table.clear(kept)
	assert(hear)(at, at.PrimaryPart)
end
local function id(job: string): string
	assert(Parts.list[`Junk{job}`], job)
	return `Junk{job}`
end

-- A mech at rest is silent. One that jumps, thrusts and falls is heard at each of these moments, once.
local walker, body = mech("7", { id("Thruster"), id("Missile") }, { Shield = 100 })
look(walker)
assert(said() == "" and next(kept) == nil)
grounded, body.AssemblyLinearVelocity = false, Vector3.new(0, 40, 0)
look(walker)
look(walker)
assert(said() == "Jump")
walker.set("Thrusting", Vector3.new(0, 0, -1))
look(walker)
look(walker)
assert(said() == "ThrustStart" and kept.Thrust == 1)
walker.set("Thrusting", nil)
body.AssemblyLinearVelocity = Vector3.new(0, -90, 0)
look(walker)
assert(kept.Thrust == nil)
grounded, body.AssemblyLinearVelocity = true, Vector3.zero
look(walker)
look(walker)
assert(said() == "Land")
-- Off a small step it neither jumps nor lands: its feet are enough.
grounded, body.AssemblyLinearVelocity = false, Vector3.new(0, -20, 0)
look(walker)
grounded = true
look(walker)
assert(said() == "")
-- A lift carries it, so its thrusters don't burn and it doesn't land.
walker.set("Thrusting", Vector3.new(0, 0, -1))
body.Anchored = true
look(walker)
assert(said() == "" and next(kept) == nil)
walker.set("Thrusting", nil)
body.Anchored = false

-- Thrusters that only lift it are heard too: as it takes off, while it holds its height in the air and on the way down.
walker.set("Lifting", true)
grounded, body.AssemblyLinearVelocity = false, Vector3.new(0, 30, 0)
look(walker)
assert(said() == "ThrustStart" and kept.Thrust == 1, "Thrusters that lift a mech are silent")
for _, speed in { 0, -60 } do
	body.AssemblyLinearVelocity = Vector3.new(0, speed, 0)
	look(walker)
	assert(said() == "" and kept.Thrust == 1, `The thrusters were cut off while it flew at {speed}`)
end
-- Boosting on top of that doesn't light them a second time, and letting go of it leaves them lifting.
walker.set("Thrusting", Vector3.new(0, 0, -1))
look(walker)
walker.set("Thrusting", nil)
look(walker)
assert(said() == "" and kept.Thrust == 1)
walker.set("Lifting", nil)
grounded, body.AssemblyLinearVelocity = true, Vector3.zero
look(walker)
assert(said() == "" and kept.Thrust == nil, "The thrusters still sound after it landed")

-- A missile locks on once.
walker.children.JunkMissile.set("Charging", true)
look(walker)
look(walker)
assert(said() == "MissileLock")
walker.children.JunkMissile.set("Charging", nil)
look(walker)
-- A kill that repairs a mech is heard for a moment.
walker.set("KillHealedAt", serverNow)
look(walker)
assert(said() == "" and kept.Repair == 1)
walker.set("KillHealedAt", serverNow - 5)
look(walker)
assert(said() == "" and kept.Repair == nil, "The repair is heard long after the kill")

-- Wheels and tracks are heard while they roll, and legs only when they skate.
local car, chassis = mech("8", { id("Wheel"), id("Track") }, { Shield = 0 })
look(car)
assert(next(kept) == nil)
chassis.AssemblyLinearVelocity = Vector3.new(50, 0, 0)
look(car)
assert(kept.Wheels and kept.Tracks and not kept.Skate and not kept.Hover)
grounded = false
look(car)
assert(next(kept) == nil, "Wheels in the air make no sound")
grounded, skating = true, true
look(car)
assert(kept.Skate)
skating = false
said()

-- Rotors: Justin on 2026-12-25 said that A "sounds like in-place hovering whereas B sounds like accelerating". So a mech
-- that floats on the spot sounds like the one, a fast one like the other, and one in between like both.
local copter, hull = mech("9", { id("Rotor") }, { Shield = 0 })
grounded = false
look(copter)
assert(kept.Hover > 0.4 and kept.HoverFast == 0)
hull.AssemblyLinearVelocity = Vector3.new(30, 0, 0)
look(copter)
assert(kept.Hover > 0.2 and kept.HoverFast > 0.2)
hull.AssemblyLinearVelocity = Vector3.new(500, 0, 0)
look(copter)
assert(kept.Hover < 0.01 and kept.HoverFast > 0.99)
-- Until the second one has its file, the first one plays alone and gets louder with speed.
missing = "HoverFast"
look(copter)
assert(kept.Hover > 0.99)
missing = nil
grounded = true
said()

-- A shield breaks and comes back, but only in a fight. A cloaked enemy gives nothing away.
car.set("Shield", 50)
car.set("Shield", 0)
assert(said() == "")
car.set("Armed", true)
car.set("Shield", 50)
car.set("Shield", 20)
car.set("Shield", 0)
assert(said() == "ShieldUp ShieldBreak")
-- The mirror shield breaks like any other.
car.children.ForbiddenShield2 = object("ForbiddenShield2", "BasePart")
car.set("Shield", 50)
car.set("Shield", 0)
assert(said() == "ShieldUp ShieldBreak")
car.set("Cloaked", true)
car.set("Shield", 50)
look(car)
assert(said() == "" and next(kept) == nil)

-- The pilot plugs in, and unplugs when the server takes the mech away. Coming home from a match is silent.
walker.set("Piloted", true)
assert(said() == "PlugIn")
leave(walker)
assert(said() == "Unplug")
local fighter = mech("7", { id("Cannon") }, { Piloted = true, InMatch = true })
look(fighter)
leave(fighter)
local trainee = mech("9", { id("Cannon") }, { Piloted = true, Armed = true })
look(trainee)
leave(trainee)
leave(car)
assert(said() == "")
fighter.set("Shield", 1)
fighter.set("Shield", 0)
assert(said() == "", "A mech that is gone is still heard")

-- A match, from the last seconds in the hangar to the end.
start("MatchSounds")
pass(0.2)
assert(kept.Hangar and not kept.Arena, "Before a fight, it sounds like the hangar everywhere")
state.set("Phase", "Fight")
isBuilding = true
pass(60)
assert(kept.Hangar and not kept.Arena and said() == "", "The builder sounds like the arena")
isBuilding = false
pass(14)
assert(kept.Arena and not kept.Hangar and said() == "", "The arena creaks as soon as someone comes in")
pass(2)
assert(said() == "Creak")
camera.CFrame.Position, camera.Focus.Position = Vector3.new(0, 8, 1300), Vector3.new(0, 8, 1300)
pass(0.1)
assert(kept.Hangar and not kept.Arena, "Behind the hangar door it sounds like the hangar")
-- The hangar for mechs of 33 cubes has a yard in its middle, and the arenas stand 16,200 studs away.
yard.set("HangarMiddle", Vector3.zero)
camera.CFrame.Position, camera.Focus.Position = Vector3.new(0, 200, 2500), Vector3.new(0, 100, 2300)
pass(0.1)
assert(kept.Hangar and not kept.Arena, "The yard sounds like the arena")
camera.CFrame.Position, camera.Focus.Position = Vector3.new(0, 50, 16200), Vector3.new(0, 50, 16200)
pass(0.1)
assert(kept.Arena and not kept.Hangar, "The arena sounds like the hangar")
yard.set("HangarMiddle", nil)
camera.CFrame.Position, camera.Focus.Position = Vector3.new(0, 8, 1300), Vector3.new(0, 8, 1300)
local pilot = mech("7", { id("Cannon") }, {})
local function count(phase: string): string
	state.set("Phase", phase)
	for left = 12, 0, -1 do
		state.set("TimeLeft", left)
	end
	return said() .. " "
end
assert(count("Break") == " ", "Someone who isn't queued hears the countdown")
player.set("Ready", true)
assert(count("Break") == string.rep("Countdown ", 10), "The end of the break is silent")
assert(count("Fight") == " " and count("End") == " ")
state.set("Phase", "Break")
pilot.set("InMatch", true)
yard.set("LiftState", "Launching")
pass(1.1)
assert(said() == "")
pass(0.7)
assert(said() == "DoorShut" and not kept.Lift)
pass(1)
assert(kept.Lift and not kept.Hangar and not kept.Arena, "The lift is all there is to hear")
yard.set("LiftState", "Raised")
assert(said() == "FightStart")
pass(0.1)
assert(not kept.Lift)
-- Someone who joins a running match late has a lift of their own, and hears it and the start of the fight like
-- everyone else. The yard's lifts stay up all along.
player.set("Lift", "Loading")
player.set("Lift", "Launching")
pass(2.8)
assert(kept.Lift and said() == "DoorShut", "A late player doesn't hear their lift")
player.set("Lift", nil)
assert(said() == "FightStart", "A late player doesn't hear the fight start")
pass(0.1)
assert(not kept.Lift)
-- The ride is longer than the wait for a creak, which only starts in the arena.
camera.CFrame.Position, camera.Focus.Position = Vector3.new(0, 50, 0), Vector3.new(0, 50, 0)
state.set("Phase", "Fight")
yard.set("LiftState", "Launching")
pass(60)
yard.set("LiftState", "Raised")
said()
pass(14)
assert(kept.Arena and said() == "", "The arena creaks right after the lift")
pass(2)
assert(said() == "Creak")
state.set("Phase", "End")
player.set("Won", true)
player.set("XP", 0)
player.set("XP", 1000000)
player.set("EarnedScrap", 50)
pass(0.5)
assert(said() == "Win")
pass(5)
assert(said() == "LevelUp", "A new level waits for the end of the music")
-- Someone who stayed in the hangar hears nothing of a match, and neither does a lift go on for a pilot who left it.
player.set("EarnedScrap", nil)
state.set("Phase", "Break")
state.set("Phase", "End")
pilot.set("InMatch", nil)
yard.set("LiftState", "Launching")
pass(4)
assert(said() == "" and not kept.Lift)
yard.set("LiftState", "Raised")
yard.set("LiftState", "Launching")
pilot.set("InMatch", true)
yard.set("LiftState", "Down")
yard.set("LiftState", "Launching")
pass(3)
assert(said() == "DoorShut" and kept.Lift)
pilot.set("InMatch", nil)
pass(0.2)
assert(not kept.Lift)
yard.set("LiftState", "Raised")
assert(said() == "")
-- From a yard, the way to the arena has no door. The lift is heard from the moment the loading screen goes away, and not before.
state.set("HasYard", true)
pilot.set("InMatch", true)
yard.set("LiftState", "Loading")
pass(5)
assert(said() == "" and not kept.Lift, "The lift is heard behind the loading screen")
yard.set("LiftState", "Launching")
pass(0.2)
assert(said() == "" and kept.Lift, "The ride up is silent")
yard.set("LiftState", "Raised")
assert(said() == "FightStart")
pass(0.1)
assert(not kept.Lift)
pilot.set("InMatch", nil)
state.set("HasYard", nil)
-- The first XP is what was saved.
player.signals.XP, player.values.XP = nil, nil
start("MatchSounds")
player.set("XP", 1000000)
pass(6)
assert(said() == "")
print("ok: mechs and matches are heard at the right moments")

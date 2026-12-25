-- A ram only counts as fast as the server saw the mech move, whatever its pilot's device claims. Runs the real
-- Collisions, MoveGuard and what they use. Mechs, blocks and the clock are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local function nothing() end

local clock = 100
local steps: { () -> () } = {}
local beats: { (number) -> () } = {}
local hits: { { mech: any, damage: number } } = {}

local boxes: { [any]: any } = {}
local modules: { [string]: any } = {
	MechHealth = {
		boxes = function(block: any)
			local box = boxes[block]
			return { { index = 1, frame = box.CFrame(), size = box.Size } }
		end,
		hitPart = function(mech: any, _: number, damage: number)
			table.insert(hits, { mech = mech, damage = damage })
		end,
		hasPassive = function()
			return false
		end,
		shred = nothing,
	},
	-- Its cutting has a test of its own.
	Blades = { add = nothing },
	MechDrive = {
		isSkating = function()
			return false
		end,
		grounded = function()
			return true
		end,
	},
	Dome = {
		holds = function()
			return true
		end,
		isUnder = function()
			return false
		end,
		ceiling = function()
			return 1800
		end,
	},
}
local shared = {}
setmetatable(shared, {
	__index = function(_, name: string)
		return `shared/{name}`
	end,
})
local services: { [string]: any } = {
	ReplicatedStorage = { Shared = shared },
	RunService = {
		PreSimulation = {
			Connect = function(_, run)
				table.insert(steps, run)
			end,
		},
		Heartbeat = {
			Connect = function(_, run)
				table.insert(beats, run)
			end,
		},
	},
}
local function load(name: string): any
	-- Some names are both a server module and a shared one, such as FirstFight.
	if string.sub(name, 1, 7) == "shared/" then
		return modules[string.sub(name, 8)] or require(`../src/{name}`)
	end
	if modules[name] == nil then
		local path = `src/server/{name}.luau`
		modules[name] = luau.load(fs.readFile(path), {
			debugName = path,
			environment = {
				CFrame = CFrame,
				Vector3 = Vector3,
				game = {
					GetService = function(_, service: string)
						return services[service]
					end,
				},
				script = {
					Parent = setmetatable({}, {
						__index = function(_, other: string)
							return other
						end,
					}),
				},
				require = load,
				os = {
					clock = function()
						return clock
					end,
				},
				Instance = {
					new = function()
						return { FireAllClients = nothing }
					end,
				},
			},
		})()
	end
	return modules[name]
end
local Collisions, MoveGuard = load("Collisions"), load("MoveGuard")

-- A mech with one block of the part `id`, `out` studs from its middle along x.
local function mech(id: string, size: any, out: number, at: any): any
	local root: any = {
		CFrame = at,
		Position = at.Position,
		AssemblyLinearVelocity = Vector3.zero,
		AssemblyAngularVelocity = Vector3.zero,
	}
	local model: any = { PrimaryPart = root, Parent = true, attributes = { Armed = true, Speed = 150 } }
	local block: any = {
		Name = id,
		Parent = model,
		Position = at.Position,
		Size = size,
		IsA = function()
			return true
		end,
		GetAttribute = function()
			return 1
		end,
		GetPropertyChangedSignal = function()
			return { Once = nothing }
		end,
	}
	block.Touched = {
		Connect = function(_, run)
			block.hit = run
			return { Disconnect = nothing }
		end,
	}
	boxes[block] = {
		Size = size,
		CFrame = function()
			return root.CFrame * CFrame.new(out, 0, 0)
		end,
	}
	function model:IsA()
		return true
	end
	function model:GetAttribute(name: string)
		return self.attributes[name]
	end
	function model:GetChildren()
		return { block }
	end
	function model:GetPivot()
		return root.CFrame
	end
	function model:PivotTo(to: any)
		root.CFrame, root.Position = to, to.Position
	end
	model.ChildAdded = { Connect = nothing }
	model.Destroying = { Once = nothing }
	model.block = block
	return model
end

local function place(model: any, at: any)
	model:PivotTo(at)
end

-- Lets `seconds` go by. `where` says where a mech is at a time since the start of this, and how fast its device says
-- it moves and spins. With `every`, news only arrives that often, the place and the speed together.
type Where = (time: number) -> (any, any, any)
local function move(model: any, seconds: number, where: Where, every: number?, after: ((time: number) -> ())?)
	local root = model.PrimaryPart
	for frame = 1, math.round(seconds * 60) do
		local time = frame / 60
		clock += 1 / 60
		local at, velocity, spin = where(if every then math.floor(time / every + 1e-6) * every else time)
		place(model, at)
		root.AssemblyLinearVelocity, root.AssemblyAngularVelocity = velocity, spin
		for _, step in steps do
			step()
		end
		if after then
			after(time)
		end
	end
end

local PLATE, BLADE = Vector3.new(24, 16, 8), Vector3.new(4, 12, 44)
local FRAME = Vector3.new(20, 20, 20)
-- How much further than the spot where they touch a test lets a target stand.
local used = 0

-- What a hit does now between `striker`, which has its block `out` studs along x, and a standing target there. Returns
-- what the target took and what the striker took. Each call uses a target of its own.
local function strike(striker: any, out: number, size: any, toward: any): (number, number)
	used += 1
	local spot = striker.PrimaryPart.CFrame * CFrame.new(out, 0, 0)
	local gap = (math.abs(toward.X) * (size.X + FRAME.X) + math.abs(toward.Z) * (size.Z + FRAME.Z)) / 2
	local target = mech("JunkFrame", FRAME, 0, CFrame.new(spot.Position + toward * gap))
	Collisions.add(target)
	-- A step for the target to be seen standing.
	for _, step in steps do
		step()
	end
	table.clear(hits)
	striker.block.hit(target.block)
	local taken, own = 0, 0
	for _, hit in hits do
		if hit.mech == target then
			taken += hit.damage
		else
			own += hit.damage
		end
	end
	return taken, own
end

local function newMech(id: string, size: any, out: number): any
	local model = mech(id, size, out, CFrame.new(used * 1000, 500, 0))
	used += 1
	Collisions.add(model)
	return model
end

local AHEAD = Vector3.new(0, 0, -1)
local function standing(at: any, velocity: any, spin: any): Where
	return function()
		return at, velocity, spin
	end
end
local function driving(from: any, velocity: any): Where
	return function(time)
		return from + velocity * time, velocity, Vector3.zero
	end
end
local function near(value: number, expected: number): boolean
	return math.abs(value - expected) < 0.5
end

-- A cheater stands still and says the mech moves at 750. Standing still hurts nobody.
local cheater = newMech("JunkRamPlate", PLATE, 0)
move(cheater, 1, standing(cheater:GetPivot(), AHEAD * 750, Vector3.zero))
local taken, own = strike(cheater, 0, PLATE, AHEAD)
assert(taken == 0 and own == 0, `A ram that stood still dealt {taken} and took {own}`)
local spinner = newMech("JunkBlade", BLADE, 52)
move(spinner, 1, standing(spinner:GetPivot(), Vector3.zero, Vector3.new(0, 10, 0)))
taken = strike(spinner, 52, BLADE, AHEAD)
assert(taken == 0, `A blade that never turned dealt {taken}`)

-- The design's table: a charge with a ram plate at 150 studs a second takes 120 off the struck part and 12 off the plate.
local function assertCharge(model: any, why: string)
	local struck, recoil = strike(model, 0, PLATE, AHEAD)
	assert(near(struck, 120) and near(recoil, 12), `{why}: a charge at 150 dealt {struck} and took {recoil}`)
end
for _, every in { 1 / 60, 1 / 20 } do
	local rammer = newMech("JunkRamPlate", PLATE, 0)
	local start = rammer:GetPivot()
	-- At every moment, not only when the last position has just arrived.
	for frames = 0, 5 do
		move(rammer, 0.6 + frames / 60, driving(start, AHEAD * 150), every)
		assertCharge(rammer, `positions every {every} s`)
	end
end

-- Says for how long a claim is still cut down while a mech moves as `where` says, after the first `after` seconds.
local function assertUncut(why: string, seconds: number, after: number, where: Where, every: number?)
	local RamSpeed = load("RamSpeed")
	local model = newMech("JunkFrame", FRAME, 0)
	local start = model:GetPivot()
	move(model, 0.5, standing(start, Vector3.zero, Vector3.zero))
	move(
		model,
		seconds,
		function(time)
			local at, velocity, spin = where(time)
			return start * at, velocity, spin
		end,
		every,
		function(time)
			if time < after then
				return
			end
			local _, velocity, spin = where(if every then math.floor(time / every + 1e-6) * every else time)
			local seenVelocity, seenSpin = RamSpeed.limit(model, velocity, spin)
			assert(
				(seenVelocity - velocity).Magnitude < 1e-3 and (seenSpin - spin).Magnitude < 1e-3,
				`{why}: after {time} s, {velocity.Magnitude} and {spin.Magnitude} counted as {seenVelocity.Magnitude} and {seenSpin.Magnitude}`
			)
		end
	)
end
-- From standing still, at the fastest a mech speeds up, to the top speed on wheels with as much thrust as counts. Below 75 nothing is at
-- stake, because bumps under 50 are free.
local function speedingUp(rate: number, top: number, way: any): Where
	return function(time)
		local speed = math.min(rate * time, top)
		local reached = top / rate
		local gone = if time < reached then rate * time ^ 2 / 2 else top * (time - reached / 2)
		return CFrame.new(way * gone), way * speed, Vector3.zero
	end
end
for _, every in { 1 / 60, 1 / 20 } do
	assertUncut("From a standing start", 2, 0.2, speedingUp(375, 475, AHEAD), every)
	-- Gravity, up to the fastest a mech falls.
	assertUncut("Falling from a height", 2, 0.2, speedingUp(196.2, 200, Vector3.new(0, -1, 0)), every)
	for _, turns in { 0.6, 2, 6 } do
		assertUncut(`Spinning at {turns}`, 2, 0.2, function(time)
			return CFrame.Angles(0, turns * time, 0), Vector3.zero, Vector3.new(0, turns, 0)
		end, every)
	end
end

-- A blade 52 studs out on a mech that spins in place cuts as before. Its tip moves forward at this moment.
local blade = newMech("JunkBlade", BLADE, 52)
local centre = blade:GetPivot()
move(blade, 1, function(time)
	return centre * CFrame.Angles(0, 2 * (time - 1), 0), Vector3.zero, Vector3.new(0, 2, 0)
end, 1 / 20)
taken = strike(blade, 52, BLADE, AHEAD)
assert(taken > 0, "A spinning blade should cut")

-- The server moves a mech itself, on a lift or with a blink. The jump is no speed.
local lifted = newMech("JunkRamPlate", PLATE, 0)
local low = lifted:GetPivot()
move(lifted, 1, standing(low, Vector3.zero, Vector3.zero))
MoveGuard.watch(lifted)
move(lifted, 0.2, standing(low + Vector3.new(0, 150, 0), AHEAD * 750, Vector3.zero))
taken = strike(lifted, 0, PLATE, AHEAD)
assert(taken == 0, `The server's own jump let a standing mech deal {taken}`)
-- A charge that blinks ahead keeps its speed.
local blinker = newMech("JunkRamPlate", PLATE, 0)
local from = blinker:GetPivot()
move(blinker, 1, driving(from, AHEAD * 150))
MoveGuard.watch(blinker)
move(blinker, 1 / 60, driving(from + AHEAD * 210, AHEAD * 150))
assertCharge(blinker, "Right after a blink")

-- A mech that moves farther than it can is put back. Neither the way out nor the way back is speed.
local jumper = newMech("JunkRamPlate", PLATE, 0)
local home = jumper:GetPivot()
MoveGuard.watch(jumper)
move(jumper, 0.5, standing(home, Vector3.zero, Vector3.zero))
place(jumper, home + AHEAD * 400)
for _, step in steps do
	step()
end
clock += 0.3
for _, beat in beats do
	beat(0.3)
end
assert((jumper:GetPivot().Position - home.Position).Magnitude < 1, "MoveGuard didn't put it back")
move(jumper, 0.05, standing(home, AHEAD * 750, Vector3.zero))
taken = strike(jumper, 0, PLATE, AHEAD)
assert(taken == 0, `Being put back let a standing mech deal {taken}`)

print("ok: a claimed speed counts for no more than the server saw, and honest rams, blades and falls stay the same")

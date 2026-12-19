-- Draws shots with the real client code on a device that is slow, or that stops drawing. Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Aim = require("../src/shared/Aim")
local Parts = require("../src/shared/Parts")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local modules: { [string]: any } = { ["./Aim"] = Aim, ["./Parts"] = { list = {} } }
local function load(path: string, environment: { [string]: any }): any
	environment.Vector3, environment.CFrame = Vector3, CFrame
	environment.require = function(module)
		return modules[module] or module
	end
	return luau.load(fs.readFile(path), { environment = environment })()
end
local Barrel = load("src/shared/Barrel.luau", {})

-- Every line that is in the world, and those that Roblox removes by itself later.
local lines: { [any]: true } = {}
local removed: { [any]: number } = {}
local waiting: { thread } = {}
local now = 0
local shared = {
	WaitForChild = function()
		return Barrel
	end,
}
local services: { [string]: any } = {
	Debris = {
		AddItem = function(_, line, seconds)
			removed[line] = seconds
		end,
	},
	ReplicatedStorage = {
		WaitForChild = function()
			return shared
		end,
	},
	RunService = {
		PreRender = {
			Wait = function()
				table.insert(waiting, coroutine.running())
				coroutine.yield()
			end,
		},
	},
}
local Tracers = load("src/client/Tracers.luau", {
	game = {
		GetService = function(_, name)
			return services[name]
		end,
	},
	workspace = "Workspace",
	Enum = { Material = { Neon = 1 } },
	Color3 = { fromRGB = function() end },
	Instance = {
		new = function()
			local line: any = {}
			function line.Destroy()
				lines[line] = nil
			end
			lines[line] = true
			return line
		end,
	},
	os = {
		clock = function()
			return now
		end,
	},
	task = {
		spawn = function(run)
			coroutine.resume(coroutine.create(run))
		end,
	},
})

local function count(): number
	local total = 0
	for _ in lines do
		total += 1
	end
	return total
end
-- What the device shows in the next picture, `seconds` later.
local function picture(seconds: number): number
	now += seconds
	local threads = waiting
	waiting = {}
	for _, thread in threads do
		assert(coroutine.resume(thread))
	end
	return count()
end
local function shot(from, to)
	return { from = from, to = to }
end

-- Long shots are whole, from end to end.
for _, length in { 0.5, 300, 2048, 3162.035, 3500, 5160 } do
	local from = Vector3.new(90, 69, -2580)
	local to = from + Vector3.new(1, 0.2, 2).Unit * length
	Tracers.show({ shot(from, to) })
	local first, last, total = math.huge, 0, 0
	for line in lines do
		assert(line.Size.Z <= 2048, "Roblox would cut this off")
		total += line.Size.Z
		for _, side in { -0.5, 0.5 } do
			local along = ((line.CFrame * CFrame.new(0, 0, side * line.Size.Z)).Position - from).Magnitude
			first, last = math.min(first, along), math.max(last, along)
		end
	end
	assert(first < 0.01 and math.abs(last - length) < 0.01 and math.abs(total - length) < 0.01, `{length} has gaps`)
	assert(picture(0.016) > 0 and picture(0.1) == 0)
end
Tracers.show({ shot(Vector3.zero, Vector3.zero) })
assert(count() == 0 and #waiting == 0)

-- A fast device shows it for 0.08 seconds.
local pair = { shot(Vector3.zero, Vector3.new(0, 0, 3000)), shot(Vector3.zero, Vector3.new(50, 0, 10)) }
Tracers.show(pair)
assert(picture(0.016) == 3 and picture(0.05) == 3 and picture(0.02) == 0)
-- A slow one shows all pieces in one picture, even if that comes long after they should be gone.
Tracers.show(pair)
assert(picture(0.5) == 3, "A slow first picture doesn't show the shot")
assert(picture(0.5) == 0)
-- Without any pictures, Roblox removes them.
Tracers.show(pair)
for line in lines do
	assert(removed[line] and removed[line] <= 5, "Lines pile up while the game is minimized")
end

-- A scattergun points along its aim, however its pellets fly and however many arrive in one message.
local at, aimAt = Vector3.new(10, 60, 5), Vector3.new(300, 40, -290)
local aim = (aimAt - at).Unit
local frame = CFrame.lookAt(Vector3.zero, aim)
local function way(degrees: number, around: number)
	return (frame * CFrame.Angles(0, 0, math.rad(around)) * CFrame.Angles(math.rad(degrees), 0, 0)).LookVector
end
local function off(target): number
	return math.deg(math.acos(math.min(1, (target - at).Unit:Dot(aim))))
end
local fan = {}
for index = 1, 8 do
	fan[index] = way(6, index * 45)
end
assert(off(Barrel.middle(at, fan, 6, aimAt)) < 0.1)
assert(off(Barrel.middle(at, { fan[7], fan[8] }, 6, aimAt)) < 0.1, "The last pellets turn the gun away")
-- The shot can get here before the new aim does.
local old = Vector3.new(-300, 40, -290)
assert(off(Barrel.middle(at, fan, 6, old)) < 0.1 and off(Barrel.middle(at, fan, 6)) < 0.1)
-- A gun never shows more than it can reach, and turns to the side that the target is on.
local function angles(seen): (number, number)
	local ahead = math.deg(math.acos(math.clamp(-seen.Unit.Z, -1, 1)))
	return ahead, math.deg(math.atan2(seen.Y, seen.X))
end
for _, reach in { 45, 90, 135 } do
	for _, ahead in { 0, 10, 44.9, 47.22, 89, 100, 134, 170 } do
		for _, around in { -120, 0, 30, 90 } do
			local tilt, turn = math.rad(ahead), math.rad(around)
			local seen = Vector3.new(math.sin(tilt) * math.cos(turn), math.sin(tilt) * math.sin(turn), -math.cos(tilt))
			local shown, side = angles(Barrel.shown(seen * 300, reach))
			assert(math.abs(shown - math.min(ahead, reach)) < 0.05, `{ahead} shows as {shown} with a reach of {reach}`)
			assert(ahead == 0 or math.abs(side - around) < 0.05, "The gun turns to the wrong side")
		end
	end
end
assert(math.abs(angles(Barrel.shown(Vector3.zAxis, 45)) - 45) < 0.05)

-- Each gun fires this many shots at once. Every gun's shots stay in one message, in order, and no message is too big.
local function packed(volley: { number }): { number }
	local shots, sizes = {}, {}
	for gun, count in volley do
		for pellet = 1, count do
			table.insert(shots, { gun = gun, pellet = pellet })
		end
	end
	local at, messageOf = 0, {}
	for index, message in Barrel.messages(shots) do
		assert(#message <= Barrel.SHOTS_PER_MESSAGE, "A message is too big to arrive")
		table.insert(sizes, #message)
		for _, shot in message do
			at += 1
			assert(shot == shots[at], "Shots got lost or mixed up")
			assert((messageOf[shot.gun] or index) == index, "The pellets of one gun were split")
			messageOf[shot.gun] = index
		end
	end
	assert(at == #shots, "Shots got lost")
	return sizes
end
assert(table.concat(packed({ 8, 8 }), " ") == "8 8", "Two scatterguns send one message each")
assert(table.concat(packed({ 1, 8, 1, 8, 1, 1 }), " ") == "10 10", "Other guns share a message with a scattergun")
assert(table.concat(packed(table.create(25, 1)), " ") == "10 10 5" and #packed({}) == 0)
for id, part in Parts.list do
	local count = part.gun and part.gun.pellets or 1
	assert(count <= Barrel.SHOTS_PER_MESSAGE, `{id} fires too many pellets for one message`)
end
print("ok: tracers are whole, show up on slow devices and go away, and scatterguns point along their aim")

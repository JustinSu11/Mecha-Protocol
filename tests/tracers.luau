-- Draws shots with the real client code, also on a device that is slow or that stops drawing. Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Aim = require("../src/shared/Aim")
local Parts = require("../src/shared/Parts")
local ShotFx = require("../src/shared/ShotFx")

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

-- Everything the code makes, and what runs before each picture.
local beams: { any } = {}
local draw: (seconds: number) -> ()
local now = 0
local shared: { [string]: any } = {
	Barrel = Barrel,
	EffectColor = { ATTRIBUTE = "Effects" },
	FxImages = { Glow = "glow" },
	ShotFx = ShotFx,
}
local function folder(items: { [string]: any }): any
	return {
		WaitForChild = function(_, name)
			return items[name]
		end,
	}
end
local services: { [string]: any } = {
	Players = { LocalPlayer = { UserId = 1 } },
	ReplicatedStorage = folder({ Shared = folder(shared) }),
	RunService = {
		PreRender = {
			Connect = function(_, run)
				draw = run
			end,
		},
	},
}
local isLight = false
local bursts = {
	seen = function()
		return true, isLight
	end,
}
local Tracers = load("src/client/Tracers.luau", {
	game = {
		GetService = function(_, name)
			return services[name]
		end,
	},
	script = { Parent = folder({ Bursts = bursts }) },
	workspace = { Terrain = "Terrain", CurrentCamera = { CFrame = CFrame.new(0, 100, 0) } },
	Enum = { TextureMode = { Stretch = "Stretch" } },
	Color3 = { fromRGB = function() end },
	ColorSequence = { new = function() end },
	NumberSequence = {
		new = function(value)
			return value
		end,
	},
	Instance = {
		new = function(class)
			local made: any = { class = class }
			if class == "Beam" then
				table.insert(beams, made)
			end
			-- What sits on a spot goes with it.
			function made:Destroy()
				for index = #beams, 1, -1 do
					if beams[index].Parent == self then
						table.remove(beams, index)
					end
				end
			end
			return made
		end,
	},
	os = {
		clock = function()
			return now
		end,
	},
})
Tracers.start()

-- The beams that show in the next picture, `seconds` after the last one.
local function picture(seconds: number): { any }
	now += seconds
	draw(seconds)
	local shown = {}
	for _, beam in beams do
		if beam.Enabled then
			table.insert(shown, beam)
		end
	end
	return shown
end
local function gun(id: string, owner: string?): any
	return {
		Name = id,
		Parent = { Name = owner or "2" },
		GetAttribute = function()
			return nil
		end,
	}
end
local function shot(id: string, from, to, owner: string?)
	return { gun = gun(id, owner), from = from, to = to }
end
picture(0.016)

-- A shot flies from the barrel to its target, and nothing of it is ever anywhere else.
for id in { JunkCannon = true, JunkMachineGun = true, JunkScattergun = true, JunkLauncher = true, JunkFlak = true } do
	for _, length in { 5, 300, 3500 } do
		local from = Vector3.new(90, 69, -2580)
		local way = Vector3.new(1, 0.2, 2).Unit
		Tracers.show({ shot(id, from, from + way * length) })
		local furthest, pictures = 0, 0
		for _ = 1, 200 do
			local shown = picture(1 / 60)
			if #shown == 0 then
				break
			end
			pictures += 1
			for _, beam in shown do
				for _, spot in { beam.Attachment0, beam.Attachment1 } do
					local offset = spot.WorldPosition - from
					local along = offset:Dot(way)
					assert((offset - way * along).Magnitude < 0.05, `{id}: a part of the shot is off its path`)
					assert(along > -0.01 and along < length + 0.01, `{id}: a part of the shot is past its target`)
					furthest = math.max(furthest, along)
				end
			end
		end
		-- It can be there and gone between two pictures, so its last one is at most one step away.
		local step = math.max(3000, length / 0.1) / 60
		assert(furthest >= length - step, `{id}: the shot never gets there, {length} studs away`)
		assert(pictures >= 1 and pictures <= 60, `{id}: the shot shows for {pictures} pictures`)
		assert(#picture(1 / 60) == 0, `{id}: something of the shot stays in the air`)
	end
end
Tracers.show({ shot("JunkCannon", Vector3.zero, Vector3.zero) })
assert(#picture(0.016) == 0)

-- A slow device shows it in one picture at least, even if that comes long after the shot should be over.
Tracers.show({ shot("JunkMachineGun", Vector3.zero, Vector3.new(0, 0, 200)) })
assert(#picture(0.5) > 0, "A slow first picture doesn't show the shot")
assert(#picture(0.5) == 0)

-- The next shots use the same beams again.
local made = #beams
for _ = 1, 50 do
	Tracers.show({ shot("JunkCannon", Vector3.zero, Vector3.new(0, 0, 900)) })
	for _ = 1, 60 do
		picture(1 / 60)
	end
end
assert(#beams == made, "Every shot leaves beams behind")

-- A phone draws only the shot itself, without its glow and its smoke.
local far = Vector3.new(0, 0, 900)
Tracers.show({ shot("JunkCannon", Vector3.zero, far) })
local all = picture(0.016)
local full = #all
-- Only the head and its tail have an edge. On 2026-12-24 the glow and the smoke ended in straight lines too, like a bar.
local soft = 0
for _, beam in all do
	if beam.Texture == "glow" then
		soft += 1
		assert(beam.TextureMode == "Stretch" and beam.TextureLength == 1, "It repeats along the shot")
		assert(beam.TextureSpeed == 0, "It runs along the shot")
	end
end
assert(soft == 2 and full == 4, "The glow and the smoke of a shot end in straight lines")
picture(3)
picture(0.016)
isLight = true
Tracers.show({ shot("JunkCannon", Vector3.zero, far) })
local light = #picture(0.016)
assert(light > 0 and light < full, "A phone draws as much as a PC")
picture(3)
picture(0.016)
isLight = false

-- While the game is minimized, nothing is drawn. New shots don't pile up until it is back.
now += 60
for _ = 1, 1000 do
	Tracers.show({ shot("JunkMachineGun", Vector3.zero, far) })
end
assert(#picture(0.016) == 0 and #beams <= made, "Shots pile up while the game is minimized")
-- And a big fight shows many shots, but not without end.
for _ = 1, 1000 do
	Tracers.show({ shot("JunkMachineGun", Vector3.zero, far) })
end
local crowd = #picture(0.016)
assert(crowd >= 200 and #beams <= 1000, "A big fight has no limit")
-- In it, players still see the shots of their own mech, also of one with 50 guns.
Tracers.show({ shot("JunkMachineGun", Vector3.zero, far, "1") })
local each = #picture(0) - crowd
assert(each > 0, "In a big fight, the player's own shots don't show")
for _ = 2, 50 do
	Tracers.show({ shot("JunkMachineGun", Vector3.zero, far, "1") })
end
assert(#picture(0) == crowd + 50 * each, "In a big fight, some guns of the player's own mech show no shots")
for _ = 1, 3 do
	picture(5)
end
-- And their own guns don't hide the shots that come at them.
for _ = 1, 1000 do
	Tracers.show({ shot("JunkMachineGun", Vector3.zero, far, "1") })
end
local ownOnly = #picture(0)
Tracers.show({ shot("JunkMachineGun", Vector3.zero, far) })
assert(#picture(0) == ownOnly + each, "The player's own guns hide the shots of others")

-- When the fight is over, nothing of it stays behind. On 2026-12-24 484 spots were still there a minute later.
for _ = 1, 20 * 60 do
	picture(1 / 60)
end
assert(#beams == 0, `{#beams} beams are left after a fight`)
Tracers.show({ shot("JunkCannon", Vector3.zero, far) })
assert(#picture(0.016) == full, "The next fight shows no shots")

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
print("ok: shots fly to their target, show up on slow devices and go away, and scatterguns point along their aim")

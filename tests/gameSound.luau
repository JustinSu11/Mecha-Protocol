--!strict
-- What the game sounds like. Justin on 2026-12-23: "Anything in the game that needs sound". On 2026-12-24: "Sounds need
-- to be better", so all of them are made again from zero.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local GameSound = require("../src/shared/GameSound")
local Parts = require("../src/shared/Parts")
local SoundFiles = require("../src/shared/SoundFiles")
local SoundStacks = require("../src/shared/SoundStacks")
local Vector3 = roblox.Vector3

local list = GameSound.list

-- Every file has a place in the table, and every sound has a file. A sound plays once all of its files are uploaded.
for name, files in SoundFiles :: { [string]: { { number } } } do
	assert(list[name], `{name} has a file and no reach`)
	for _, file in files do
		assert(#file == 2 and file[2] > 0 and file[2] <= 1.5, `{name} has a wrong volume`)
		assert((file[1] == 0) == (files[1][1] == 0), `Only some files of {name} are uploaded`)
	end
end
-- A stack is several recordings at once, and each of them dies away by itself, so a loop can't be one.
for name, layers in SoundStacks do
	assert(list[name] and not list[name].loops and #layers > 1, `{name} isn't a stack`)
	for _, layer in layers do
		assert(layer.asset > 0 and layer.volume > 0 and layer.volume <= 1.5, `{name} has a wrong volume`)
		assert(layer.speed and layer.speed > 0 and layer.hold and layer.fade and layer.fade > 0, name)
	end
end
for name, sound in list do
	assert(((SoundFiles :: any)[name] ~= nil) ~= (SoundStacks[name] ~= nil), `{name} needs files or a stack`)
	assert(#sound.takes > 0 and sound.most > 0)
	assert(not sound.loops or #sound.takes == 1, `{name} is a loop, which has one recording`)
	assert(
		not sound.near or (sound.farthest and sound.near < sound.farthest),
		`{name} is full when it is out of hearing`
	)
end

-- Every gun is heard, in every grade and design, by whoever it can hit, with their camera 320 studs behind their mech. A
-- sound has faded to nothing at its farthest, so it carries at least 1.25 times as far as that.
for id, part in Parts.list do
	local gun = part.gun
	if not gun then
		continue
	end
	local job = Parts.jobs[id]
	local isElsewhere = gun.mend ~= nil or job == "Fist"
	local fire = GameSound.fire(id)
	assert((fire ~= nil) ~= isElsewhere, `{id} has the wrong sound`)
	assert(list[GameSound.armor(id)] and list[GameSound.burst(id, true)] and list[GameSound.burst(id, false)])
	local farthest = list[fire or if gun.mend then "RepairBeam" else "Punch"].farthest
	assert(farthest and farthest >= 1.25 * (gun.range + 320), `{id} hits from out of hearing`)
end
assert(GameSound.fire("JunkLegs") == nil)
-- Four machine guns fire 10 shots a second, and a shot lasts 0.37 seconds. None of them cuts another off.
assert(list.MachineGun.most >= 10 * 0.37)
-- Whoever hears a cannon fire also hears it hit.
assert(list[GameSound.armor("JunkCannon")].farthest == list.Cannon.farthest)

-- A railgun is energy, so nothing it does sounds like a bullet, and nothing that shoots bullets sounds like it. Justin on
-- 2026-12-24: "Some of our weapons are actual bullets, where some of our weapons are energy and plasma [...] I meant the
-- part name like cannon vs railgun".
for id, part in Parts.list do
	if part.gun then
		local isRail = Parts.jobs[id] == "Railgun"
		assert((GameSound.fire(id) == "Railgun") == isRail and (GameSound.armor(id) == "RailgunHit") == isRail, id)
	end
end

-- A harder hit is louder, and one bullet is still heard.
local hit = GameSound.hit
assert(hit(360) > hit(224) and hit(224) == 1 and hit(224) > hit(32) and hit(0) > 0 and hit(100000) <= 1.5)
assert(GameSound.clash(200) == 1 and GameSound.clash(20) < 1 and GameSound.clash(1) > 0 and GameSound.clash(9999) == 1)
-- A small hop is only heard as steps, and a deep fall is louder than a short one.
assert(GameSound.land(20) == 0 and GameSound.land(70) > 0.5 and GameSound.land(120) > GameSound.land(70))
-- What rolls is silent while it stands, and louder the faster it is.
assert(GameSound.roll(0) == 0 and GameSound.roll(1) == 0 and GameSound.roll(150) == 1)
assert(GameSound.roll(75) > 0 and GameSound.roll(75) < GameSound.roll(125))
-- Better crates sound better, with the same four steps as the show.
for grade, strength in { [1] = 1, [3] = 1, [4] = 2, [6] = 2, [7] = 3, [9] = 3, [10] = 4, [12] = 4 } do
	assert(GameSound.rattle(grade) == `CrateRattle{strength}`, `A crate of grade {grade} rattles like another one`)
end
assert(GameSound.crate(1) == "CrateOpen1" and GameSound.crate(3) == "CrateOpen1")
assert(
	GameSound.crate(4) == "CrateOpen2" and GameSound.crate(7) == "CrateOpen3" and GameSound.crate(12) == "CrateOpen4"
)

-- Justin on 2026-12-25, on the sets and on three Forbidden parts: they "should just use the same sounds as the part it
-- belongs to, i.e., if it is a cannon it makes cannon sounds".
local plain: { [string]: string } = {}
for id, part in Parts.list do
	local job = Parts.jobs[id]
	if part.gun then
		local sound = `{GameSound.fire(id)} {GameSound.armor(id)} {GameSound.burst(id, false)}`
		plain[job] = plain[job] or sound
		assert(plain[job] == sound, `{id} doesn't sound like every other {job}`)
	end
end
-- Those that he wants silent, because they play at the same time as something else or only annoy.
for _, name in
	{
		"Paint",
		"Invite",
		"Announce",
		"AlertRare",
		"Emote",
		"Dance",
		"SquadUp",
		"HitSelf",
		"PartLost",
		"DomeHit",
		"EnergyEmpty",
		"AbilityReady",
	}
do
	assert(not list[name], `{name} is silent since 2026-12-25`)
end

-- Rotors on the spot sound like one thing and at full speed like another, and in between nobody hears a step: the two
-- together only get louder with speed, and slowly.
local still, fast = GameSound.hover(0)
assert(still > 0.4 and still < 1 and fast == 0)
still, fast = GameSound.hover(9999)
assert(still < 1e-6 and math.abs(fast - 1) < 1e-6)
local before = 0
for speed = 0, 200 do
	still, fast = GameSound.hover(speed)
	local power = math.sqrt(still ^ 2 + fast ^ 2)
	assert(
		power >= before - 1e-6 and (speed == 0 or power < before * 1.05),
		`The rotors jump at {speed} studs a second`
	)
	before = power
end

-- Justin on 2026-12-24, on a cannon's shell: "if it hits metal than B if it hits terrain then A".
assert(GameSound.armor("JunkCannon") == "CannonHit" and GameSound.scenery("JunkCannon", "CorrodedMetal") == "CannonHit")
assert(GameSound.scenery("JunkCannon", "Rock") == "CannonGround")
assert(GameSound.scenery("JunkMachineGun", "Rock") == nil and GameSound.scenery("JunkRailgun", "Metal") == nil)
assert(list.CannonGround.farthest == list.Cannon.farthest, "Whoever hears a cannon fire also hears it land")

-- Every sound that the client asks for by name exists, and every sound is asked for somewhere.
local sources = fs.readFile("src/shared/GameSound.luau")
for _, file in fs.readDir("src/client") do
	local source = fs.readFile(`src/client/{file}`)
	if string.find(source, "GameSounds", 1, true) then
		sources ..= source
		for call, name in string.gmatch(source, 'GameSounds%.(%l+)%(%s*"(%w+)"') do
			assert(list[name], `{file} asks for {name}, which doesn't exist`)
			assert(
				(call == "keep") == (list[name].loops == true) or call == "has",
				`{file}: {name} is a loop or it isn't`
			)
		end
	end
end
for name in list do
	assert(string.find(sources, `"{name}"`, 1, true), `Nothing plays {name}`)
end

-- Whoever makes the sounds works from this list, so none is missing there.
local wanted = fs.readFile("sounds/game/README.md")
for name in list do
	assert(string.find(wanted, `\`{name}\``, 1, true), `sounds/game/README.md doesn't ask for {name}`)
end

-- Play the client's part without Studio.
type Heard = { name: string, id: string, volume: number, at: any, sound: any }
local clock = 0
local heard: { Heard } = {}
local made: { any } = {}
local shots: ((any) -> ())? = nil
local beat: ((number) -> ())? = nil
local instances: { any } = {}
local function make(class: string)
	local new: { [string]: any } = { ClassName = class, Playing = false }
	table.insert(instances, new)
	if class == "Sound" then
		new.TimeLength = 0.6
	elseif class == "SoundGroup" then
		new.Volume = 0.5
	end
	function new.FindFirstChild(_, name)
		for _, child in instances do
			if child.Parent == new and child.Name == name then
				return child
			end
		end
		return nil
	end
	function new.IsA(_, name)
		return name == class
	end
	function new.Play()
		new.Playing = true
		if class == "Sound" then
			local at = new.Parent.WorldPosition
			table.insert(heard, { name = new.Name, id = new.SoundId, volume = new.Volume, at = at, sound = new })
		end
	end
	function new.Stop()
		new.Playing = false
	end
	function new.Cancel() end
	if class == "Sound" then
		table.insert(made, new)
	end
	return new
end
local event = make("UnreliableRemoteEvent")
event.OnClientEvent = {
	Connect = function(_, run)
		shots = run
	end,
}
local camera = { CFrame = { Position = Vector3.zero } }
local function client(rules: any): any
	table.clear(instances)
	table.clear(made)
	table.clear(heard)
	local function child(_, name)
		return if name == "Shots" then event else name
	end
	local services: { [string]: any } = {
		ContentProvider = { PreloadAsync = function() end },
		ReplicatedStorage = {
			WaitForChild = function(_, name)
				return if name == "Shared" then { WaitForChild = child } else child(nil, name)
			end,
		},
		RunService = {
			Heartbeat = {
				Connect = function(_, run)
					beat = run
				end,
			},
		},
		SoundService = make("SoundService"),
		TweenService = {
			Create = function(_, sound, info, goal)
				local tween = make("Tween")
				tween.Completed = {
					Once = function(_, run)
						tween.complete = run
					end,
				}
				function tween.Play()
					sound.FadesTo, sound.fade, sound.fadeInfo = goal.Volume, tween, info
				end
				return tween
			end,
		},
	}
	local loaded: any = luau.load(fs.readFile("src/client/GameSounds.luau"), {
		environment = {
			game = {
				GetService = function(_, name)
					return services[name]
				end,
			},
			require = function(name)
				return if name == "GameSound"
					then rules
					elseif name == "MechSize" then (require)("../src/shared/MechSize")
					else {}
			end,
			workspace = { CurrentCamera = camera, Terrain = {} },
			Instance = { new = make },
			TweenInfo = {
				new = function(seconds, _, _, _, _, delay)
					return { seconds = seconds, delay = delay }
				end,
			},
			Enum = {
				RollOffMode = { InverseTapered = 1 },
				EasingStyle = { Exponential = 1 },
				EasingDirection = { Out = 1 },
			},
			Random = {
				new = function()
					return {
						NextNumber = function(_, _, most)
							return most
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
				spawn = function(run)
					run()
				end,
			},
		},
	})()
	loaded.start()
	return loaded
end
local function wait(seconds: number)
	clock += seconds
	assert(beat, "Nothing runs every frame")(seconds)
end
local function fire(...: any)
	table.clear(heard)
	assert(shots, "Nothing listens to the shots")({ ... })
	return #heard
end
local near = Vector3.new(0, 0, -200)
local function gun(name: string, at: any?, mech: any?): any
	return { Name = name, Position = at or near, Parent = mech }
end
-- The stand-in's sounds play until they are stopped, so this ends all of them.
local function finish()
	for _, sound in made do
		sound.Playing = false
	end
end

-- Until the files are uploaded, everything is silent, and nothing asks for asset 0.
local empty = table.clone(GameSound)
empty.list = table.clone(list)
for name, sound in list do
	local silent = table.clone(sound)
	silent.takes = { { asset = 0, volume = 1 } }
	empty.list[name] = silent
end
local sounds = client(empty)
assert(fire({ gun = gun("JunkRailgun") }, { gun = gun("JunkMachineGun") }) == 0, "It asks for a file that isn't there")
wait(1)
assert(not sounds.has("Step") and not sounds.play("Step", near), "The stand-in for a step has to know")
sounds.keep("Thrust", "a mech", near)
sounds.stop("CrateRattle4")
wait(0.1)
assert(#heard == 0)

-- A railgun's hit has no file of its own yet, so it sounds like a bullet's.
local waiting = table.clone(GameSound)
waiting.list = table.clone(list)
waiting.list.Hit = table.clone(list.Hit)
waiting.list.Hit.takes = { { asset = 1, volume = 1 } }
waiting.list.RailgunHit = table.clone(list.RailgunHit)
waiting.list.RailgunHit.takes = { { asset = 0, volume = 1 } }
sounds = client(waiting)
sounds.hit({}, near, 50, "JunkRailgun")
assert(#heard == 1 and heard[1].name == "Hit", "A railgun's hit is silent until it has a file")

-- With every file there. Each has a number of its own.
local full = table.clone(GameSound)
full.list = table.clone(list)
local number = 0
local volumes: { [string]: number } = {}
for name, sound in list do
	local copy = table.clone(sound)
	copy.takes = {}
	for index, take in sound.takes do
		number += 1
		copy.takes[index] = table.clone(take)
		copy.takes[index].asset = number
		volumes[`rbxassetid://{number}`] = take.volume
	end
	full.list[name] = copy
end
-- How loud a sound plays next to the volume of its own recording, since each recording of a machine gun has its own.
local function share(sound: Heard): number
	return sound.volume / volumes[sound.id]
end
local function isPlain(sound: Heard): boolean
	return math.abs(share(sound) - 1) < 1e-6
end
sounds = client(full)
-- One shot is heard once, also when it goes on through a part it broke.
local rail = gun("JunkRailgun")
assert(fire({ gun = rail }, { gun = rail }) == 1 and heard[1].name == "Railgun")
assert(fire({ gun = rail }, { gun = gun("JunkRailgun") }) == 2, "Two guns are two shots")
assert(fire({ gun = gun("JunkMortar") }) == 1 and heard[1].name == "Mortar" and fire({}) == 0)
assert(fire({ gun = gun("JunkRepairBeam") }) == 0 and fire({ gun = gun("JunkFist") }) == 0)
-- A machine gun doesn't repeat one recording.
local rivet = gun("JunkMachineGun")
fire({ gun = rivet })
local first = heard[1].id
wait(0.15)
fire({ gun = rivet })
assert(heard[1].id ~= first, "The same recording twice in a row")
-- A flak gun's shot is a stack: all of its recordings play at once, from one place, and higher or lower together.
local flak = list.Flak.takes
local flakGun = gun("JunkFlak")
assert(fire({ gun = flakGun }) == #flak, "A part of the flak gun's shot is missing")
local shot = table.clone(heard)
for index, each in shot do
	local take, sound = flak[index], each.sound
	assert(each.name == "Flak" and isPlain(each) and sound.Parent == shot[1].sound.Parent and each.at == near)
	assert(
		math.abs(sound.PlaybackSpeed / assert(take.speed) - shot[1].sound.PlaybackSpeed / assert(flak[1].speed)) < 1e-6
	)
	assert(sound.FadesTo == 0 and sound.fadeInfo.delay == take.hold and sound.fadeInfo.seconds > assert(take.fade))
end
-- Its voice is free once all of them have died away, and then plays them again. The end of an old fade doesn't end them.
local function shoots(): any
	fire({ gun = flakGun })
	return heard[1].sound
end
for _ = 2, list.Flak.most do
	assert(shoots() ~= shot[1].sound, "A shot cuts off the one before it")
end
local oldFades = {}
for index, each in shot do
	oldFades[index] = each.sound.fade
	each.sound.fade.complete()
	assert(not each.sound.Playing, "A silent recording goes on")
end
assert(shoots() == shot[1].sound, "The free voice isn't used")
for index, each in shot do
	oldFades[index].complete()
	assert(each.sound.Playing, "An old fade ends the next shot")
end
-- Out of hearing, nothing plays.
assert(fire({ gun = gun("JunkScattergun", Vector3.new(3000, 0, 0)) }) == 0)
assert(fire({ gun = gun("JunkMachineGun", Vector3.new(3000, 0, 0)) }) == 1)
wait(1)
local mech, enemy = {}, {}
local left = gun("JunkMachineGun", near, mech)

-- Shots of one mech that come 27 times a second are heard as one fast gun, not as an echo, and are louder than one gun
-- alone. Another mech's gun counts for itself.
local four = {}
for index = 1, 4 do
	four[index] = gun("JunkMachineGun", near, mech)
end
local loud, times = 0, 0
for shot = 0, 26 do
	times += fire({ gun = four[shot % 4 + 1] })
	loud = if heard[1] then share(heard[1]) else loud
	wait(1 / 27)
end
assert(times >= 9 and times <= 17, `{times} shots in a second`)
assert(loud > 1.2 and loud < 1.5, "Four guns are as loud as one, or far too loud")
wait(0.1)
fire({ gun = four[1] }, { gun = gun("JunkMachineGun", near, enemy) })
assert(#heard == 2 and isPlain(heard[2]), "One mech's gun silences another's")
wait(1)
-- Four machine guns fire 10 times a second, and each of their shots is heard.
for shot = 0, 9 do
	assert(fire({ gun = four[shot % 4 + 1] }) == 1 and isPlain(heard[1]), "A shot of four guns is lost")
	wait(0.1)
end
wait(1)
fire({ gun = four[1] })
wait(0.02)
assert(fire({ gun = four[2] }) == 0, "Two shots of one mech at once")
wait(1)
fire({ gun = four[1] })
assert(isPlain(heard[1]), "A new burst starts too loud")
wait(1)
table.clear(heard)
for _ = 1, 6 do
	fire({ gun = left })
	assert(#heard == 1 and isPlain(heard[1]), "A gun that fires alone loses a shot")
	wait(0.15)
end
wait(1)

-- Four machine guns on one mech are heard as separate hits, and a harder hit always gets through.
local target, other = {}, {}
table.clear(heard)
for _ = 1, 27 do
	clock += 1 / 27
	sounds.hit(target, near, 9, "JunkMachineGun")
end
assert(#heard >= 5 and #heard <= 13, `{#heard} hits in a second`)
sounds.hit(target, near, 9, "JunkMachineGun")
table.clear(heard)
sounds.hit(target, near, 120, "JunkCannon")
sounds.hit(other, near, 9, "JunkMachineGun")
sounds.hit({}, near, 140, "JunkMissile")
assert(
	#heard == 3 and heard[1].name == "CannonHit" and heard[2].name == "Hit" and heard[3].name == "HeavyHit",
	"A cannon's hit got lost under a machine gun's, or sounds like another one"
)

-- Ten parts that break at once are a few sounds, and a sound without a place plays right in the ears.
table.clear(heard)
for _ = 1, 10 do
	sounds.play("PartBreak", near)
end
assert(#heard == 1)
assert(sounds.play("Kill") and heard[2].name == "Kill" and heard[2].at == nil)
assert(sounds.play("PartBreak", Vector3.new(5000, 0, 0)) and #heard == 2, "It has a file, also when nobody hears it")

-- A loop starts softly, goes on as long as something keeps it, moves along, and ends by itself.
local function playing(name: string): { any }
	local found = {}
	for _, sound in made do
		if sound.Name == name and sound.Playing then
			table.insert(found, sound)
		end
	end
	return found
end
local function frames(seconds: number, each: (() -> ())?)
	for _ = 1, math.ceil(seconds * 30) do
		clock += 1 / 30
		if each then
			each()
		end
		assert(beat)(1 / 30)
	end
end
table.clear(heard)
local spot = near
local function thrust()
	sounds.keep("Thrust", target, spot)
end
frames(1 / 30, thrust)
local full_volume = list.Thrust.takes[1].volume
local thrusts = playing("Thrust")
assert(#thrusts == 1 and thrusts[1].Looped and thrusts[1].Volume < full_volume / 2, "The loop starts with a click")
-- Justin on 2026-12-25: "make sure the transition between the burn and light is smooth". `ThrustStart` is 0.8 seconds
-- long and dies away from its middle on, so the burn has to rise under it all that time.
frames(0.3, thrust)
local rising = thrusts[1].Volume / full_volume
assert(rising > 0.3 and rising < 0.8, `The burn is at {rising} while the light dies away`)
spot = Vector3.new(50, 0, 0)
frames(2, thrust)
assert(#heard == 1, "A loop starts again and again")
assert(math.abs(thrusts[1].Volume - full_volume) < 1e-6 and thrusts[1].Parent.WorldPosition == spot)
frames(1)
assert(#playing("Thrust") == 0, "The loop goes on after its mech is gone")
-- The next one uses the same voice, so a match doesn't fill up with sounds.
local count = #made
frames(1, thrust)
frames(1)
assert(#made == count, "Every loop makes new sounds")
-- Of a whole crowd, only the closest are heard.
frames(1, function()
	for index = 1, 20 do
		sounds.keep("Thrust", index, Vector3.new(index * 20, 0, 0))
	end
end)
local crowd = playing("Thrust")
assert(#crowd == list.Thrust.most, `{#crowd} thrusters at once`)
for _, sound in crowd do
	assert(sound.Parent.WorldPosition.X <= 20 * list.Thrust.most, "A far mech is heard and a close one isn't")
end
-- A loop of what is out of hearing doesn't play.
frames(2)
frames(1, function()
	sounds.keep("Thrust", target, Vector3.new(2000, 0, 0))
end)
assert(#playing("Thrust") == 0)
-- A crate that the player skips stops rattling.
sounds.play("CrateRattle4")
sounds.stop("CrateRattle4")
assert(playing("CrateRattle4")[1].FadesTo == 0)

-- Sounds repeat with a small change in pitch. Those with notes don't, so that a crate's chord and the parts that show
-- up in it stay in one key. Three parts make a chord: each one sounds higher, all within an octave of the file.
sounds.play("CrateLand")
assert(playing("CrateLand")[1].PlaybackSpeed ~= 1, "Every repeat sounds the same")
for _, name in { "CrateOpen4", "Fuse", "Reward", "LevelUp", "Win", "Reveal" } do
	sounds.play(name)
	assert(playing(name)[1].PlaybackSpeed == 1, `{name} is out of tune`)
end
local steps = GameSound.REVEAL_STEPS
assert(#steps == 3 and steps[1] == 0 and steps[2] > steps[1] and steps[3] > steps[2] and steps[3] < 12)
finish()
sounds.play("Reveal", nil, nil, steps[3])
assert(math.abs(playing("Reveal")[1].PlaybackSpeed - 1.498) < 0.001, "The third part has to sound a fifth higher")

-- A far sound never cuts off a near one. Nearer than `near`, every sound is at full volume and counts as near.
sounds = client(full)
local voiceCount = list.MachineGun.most
local far = Vector3.new(1500, 0, 0)
local function shoot(at: any?): Heard?
	table.clear(heard)
	assert(sounds.play("MachineGun", at), "It has a file, also when it is dropped")
	return heard[1]
end
local function fill(at: any, count: number?): { Heard }
	local shot = {}
	for _ = 1, count or voiceCount do
		table.insert(shot, (assert(shoot(at), "A shot is missing")))
	end
	return shot
end
local filled = fill(near)
assert(not shoot(far), "A far shot cuts off a near one")
for _, each in filled do
	assert(each.sound.Playing and each.sound.Parent.WorldPosition == near, "A near shot started again")
end
-- With one far one among them, a near shot takes its place, and leaves the near ones.
finish()
fill(near, 5)
local distant = assert(shoot(far))
fill(near, voiceCount - 6)
local nearer = shoot(near)
assert(nearer and nearer.sound == distant.sound, "It doesn't take the far one's place")
-- A free voice is used, also by a far shot.
finish()
filled = fill(near)
local ended = filled[8].sound
ended.Playing = false
local used = shoot(far)
assert(used and used.sound == ended, "The free voice isn't used")
-- Within `near`, all count as the same, and a mech that walks away a little doesn't lose its shots.
finish()
fill(Vector3.new(100, 0, 0))
assert(shoot(Vector3.new(300, 0, 0)), "Two sounds at full volume aren't equal")
finish()
fill(Vector3.new(730, 0, 0))
assert(shoot(Vector3.new(790, 0, 0)), "A mech that walks away loses its shots")
-- A sound that is dropped doesn't count for the gap.
for _ = 1, list.PartBreak.most do
	wait(1)
	sounds.play("PartBreak", near)
end
wait(1)
table.clear(heard)
sounds.play("PartBreak", Vector3.new(1100, 0, 0))
assert(#heard == 0)
sounds.play("PartBreak", near)
assert(#heard == 1, "A sound that never played holds the next one back")

-- The camera follows a mech of 330 studs from 900 studs away. Its own steps are heard, and another mech's there aren't.
sounds = client(full)
local root = {
	Position = Vector3.new(0, 0, -900),
	Parent = {
		GetAttribute = function()
			return 330
		end,
	},
	IsA = function()
		return true
	end,
}
local looking = camera :: any
looking.CameraSubject = root
table.clear(heard)
sounds.play("Step", root.Position - Vector3.new(0, 165, 0))
assert(#heard == 1, "A giant mech's own steps are silent")
sounds.play("Step", Vector3.new(1400, 0, 0))
assert(#heard == 1, "Another mech's steps carry farther than before")
-- The camera of a mech of 120 studs hangs 320 studs back, one of 330 studs 880. A gun that hits from the far side is
-- heard as from 320 studs behind the mech, see "You hear any gun that could hit you" in docs/DESIGN.md.
local reach = list.Cannon.farthest
looking.CFrame = { Position = Vector3.zero }
root.Position = Vector3.new(0, 0, -880)
sounds.play("Cannon", Vector3.new(0, 0, -880 - (reach - 320) + 1))
assert(#heard == 2, "A giant mech gets hit by a gun that its pilot doesn't hear")
sounds.play("Cannon", Vector3.new(0, 0, -880 - (reach - 320) - 1))
assert(#heard == 2, "A gun carries farther for the pilot of a giant mech than for others")
looking.CameraSubject = nil

-- What Justin wants no sound for: "No sound for this one" and "Lets not use a sound for this", 2026-12-27.
for _, name in { "LowPower", "CloakOff", "PlugIn", "Unplug", "FightStart", "Alert" } do
	assert(not list[name] and not (SoundFiles :: any)[name], `{name} is back`)
end

-- The settings turn the music and everything else down on their own.
sounds = client(full)
table.clear(heard)
sounds.play("Kill")
sounds.keep("Arena", "arena")
frames(0.1)
assert(#heard == 2 and heard[1].sound.SoundGroup.Name == "Game" and heard[2].sound.SoundGroup.Name == "Music")

print("ok: every sound has a file, a place and a use, and loops end by themselves")

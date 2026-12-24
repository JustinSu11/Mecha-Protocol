--!strict
-- What the game sounds like. Justin on 2026-12-23: "Anything in the game that needs sound". On 2026-12-24: "Sounds need
-- to be better", so all of them are made again from zero.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local GameSound = require("../src/shared/GameSound")
local Parts = require("../src/shared/Parts")
local Sets = require("../src/shared/Sets")
local ShotKind = require("../src/shared/ShotKind")
local SoundFiles = require("../src/shared/SoundFiles")
local UiSound = require("../src/shared/UiSound")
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
for name, sound in list do
	assert((SoundFiles :: any)[name], `{name} has no file`)
	assert(#sound.takes > 0 and sound.most > 0)
	assert(not sound.loops or #sound.takes == 1, `{name} is a loop, which has one recording`)
	assert(
		not sound.near or (sound.farthest and sound.near < sound.farthest),
		`{name} is full when it is out of hearing`
	)
end

-- Every gun is heard, in every grade and design, as far away as it can hit.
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
	if id == `Junk{job}` then
		local farthest = list[fire or if gun.mend then "RepairBeam" else "Punch"].farthest
		assert(farthest and farthest >= gun.range, `{id} hits from out of hearing`)
	end
end
assert(GameSound.fire("JunkLegs") == nil)
-- Four machine guns fire every 0.15 seconds each, and a shot lasts 0.37 seconds. None of them cuts another off.
assert(list.MachineGun.most >= 4 / 0.15 * 0.37)
-- Whoever hears a cannon fire also hears it hit.
assert(list[GameSound.armor("JunkCannon")].farthest == list.Cannon.farthest)

-- A gun sounds like what it shoots, and so does its hit. Justin on 2026-12-24: "Some of our weapons are actual bullets,
-- where some of our weapons are energy and plasma [...] their weapon sounds should sound like that too."
local function heardFrom(id: string): { string }
	return { GameSound.fire(id) or "", GameSound.armor(id), GameSound.burst(id, true), GameSound.burst(id, false) }
end
for name in GameSound.INSTEAD do
	list[name].takes[1].asset = 0
end
for id in ShotKind.guns do
	for _, name in heardFrom(id) do
		assert(name == "" or not GameSound.INSTEAD[name], `{id} is silent, because {name} has no file yet`)
	end
end
for name in GameSound.INSTEAD do
	list[name].takes[1].asset = 1
end
local played: { [string]: true } = {}
for id, part in Parts.list do
	if not part.gun or part.gun.mend or part.gun.punch then
		continue
	end
	local kind = ShotKind.of(id)
	for _, name in heardFrom(id) do
		played[name] = true
		local own = string.match(name, "Energy$") or string.match(name, "Plasma$") or "Bullet"
		assert(own == kind or name == "Railgun", `{part.name} shoots {kind} and plays {name}`)
	end
end
for name, plain in GameSound.INSTEAD do
	assert(played[name], `No gun plays {name}`)
	assert(#list[name].takes == #list[plain].takes, `{name} has other takes than {plain}`)
	list[name].takes[1].asset = (SoundFiles :: any)[name][1][1]
end

-- A harder hit is louder, and one bullet is still heard.
local hit = GameSound.hit
assert(hit(300) > hit(120) and hit(120) == 1 and hit(120) > hit(9) and hit(0) > 0 and hit(100000) <= 1.5)
assert(GameSound.clash(200) == 1 and GameSound.clash(20) < 1 and GameSound.clash(1) > 0 and GameSound.clash(9999) == 1)
-- A small hop is only heard as steps, and a deep fall is louder than a short one.
assert(GameSound.land(20) == 0 and GameSound.land(70) > 0.5 and GameSound.land(120) > GameSound.land(70))
-- What rolls is silent while it stands, and louder the faster it is.
assert(GameSound.roll(0) == 0 and GameSound.roll(1) == 0 and GameSound.roll(60) == 1)
assert(GameSound.roll(30) > 0 and GameSound.roll(30) < GameSound.roll(50))
-- Better crates sound better, with the same four steps as the show.
assert(GameSound.crate(1) == "CrateOpen1" and GameSound.crate(3) == "CrateOpen1")
assert(
	GameSound.crate(4) == "CrateOpen2" and GameSound.crate(7) == "CrateOpen3" and GameSound.crate(12) == "CrateOpen4"
)
assert(GameSound.alert(10) == "Alert" and GameSound.alert(11) == "AlertRare" and GameSound.alert(12) == "AlertRare")

-- Every set from Extinction Grade on has a voice, and nothing below has one.
local withVoice = 0
for _, set in Sets.list do
	if set.grade >= 10 then
		withVoice += 1
	end
end
assert(withVoice == 15, "A set has no voice yet: mix one, or this list is wrong")
for id, part in Parts.list do
	for _, isHit in { true, false } do
		local voice = GameSound.voice(id, isHit)
		assert(not voice or (part.grade >= 10 and list[voice]), `{id} has the voice {voice}`)
		assert(voice or part.grade < 10 or not Sets.of[id], `{id} has no voice`)
	end
end
assert(Parts.list[GameSound.MIRROR], "The mirror shield has another ID now")
assert(
	GameSound.voice("ForbiddenEmp2", false) == "DragonEmp" and GameSound.voice("ForbiddenBlink2", false) == "WolfBlink"
)
-- A strong part isn't louder than a weak one: with its voice, a sound has the power it has alone.
for _, name in { "Railgun", "MachineGun", "Emp", "Hit", "Blade", "Drone" } do
	local down, over = GameSound.shares(name)
	assert(down < 1 and down > 0.5 and over > 0 and over <= 1, `{name} drowns in its voice`)
end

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
	if not GameSound.isVoice(name) and not GameSound.INSTEAD[name] then
		assert(string.find(sources, `"{name}"`, 1, true), `Nothing plays {name}`)
	end
end

-- Whoever makes the sounds works from this list, so none is missing there.
local wanted = fs.readFile("sounds/game/README.md")
for name in list do
	assert(string.find(wanted, `\`{name}\``, 1, true), `sounds/game/README.md doesn't ask for {name}`)
end
for name in UiSound.list do
	assert(string.find(wanted, `\`Ui{name}\``, 1, true), `sounds/game/README.md doesn't ask for Ui{name}`)
end

-- Play the client's part without Studio.
type Heard = { name: string, id: string, volume: number, at: any, sound: any }
local clock = 0
local heard: { Heard } = {}
local made: { any } = {}
local shots: ((any) -> ())? = nil
local beat: ((number) -> ())? = nil
local function make(class: string)
	local new: { [string]: any } = { ClassName = class, Playing = false }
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
		SoundService = {
			FindFirstChild = function()
				return nil
			end,
		},
		TweenService = {
			Create = function(_, sound, _, goal)
				local tween = make("Tween")
				function tween.Play()
					sound.FadesTo = goal.Volume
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
				return if name == "GameSound" then rules else {}
			end,
			workspace = { CurrentCamera = camera, Terrain = {} },
			Instance = { new = make },
			TweenInfo = { new = function() end },
			Enum = { RollOffMode = { InverseTapered = 1 } },
			Random = {
				new = function()
					return {
						NextNumber = function()
							return 0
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
sounds.stop("CrateRattle")
wait(0.1)
assert(#heard == 0)

-- With every file there. Each has a number of its own.
local full = table.clone(GameSound)
full.list = table.clone(list)
local number = 0
for name, sound in list do
	local copy = table.clone(sound)
	copy.takes = {}
	for index, take in sound.takes do
		number += 1
		copy.takes[index] = { asset = number, volume = take.volume }
	end
	full.list[name] = copy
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
fire({ gun = rivet })
assert(heard[1].id ~= first, "The same recording twice in a row")
-- Out of hearing, nothing plays.
assert(fire({ gun = gun("JunkMachineGun", Vector3.new(1300, 0, 0)) }) == 0)
assert(fire({ gun = gun("JunkRailgun", Vector3.new(1300, 0, 0)) }) == 1)
-- The last shot of a mech's machine guns rolls away once, when all of them have stopped, where the last one fired.
wait(1)
local mech, enemy = {}, {}
local left, right = gun("JunkMachineGun", near, mech), gun("JunkMachineGun", Vector3.new(50, 0, 0), mech)
local function rolls(): { Heard }
	local found = {}
	for _, each in heard do
		if each.name == "MachineGunTail" then
			table.insert(found, each)
		end
	end
	return found
end
for _ = 1, 10 do
	fire({ gun = left })
	-- Frames take turns, so a shot can come a little late.
	wait(0.09)
	fire({ gun = right })
	wait(0.09)
	assert(#rolls() == 0, "It rolls away in the middle of a burst")
end
fire({ gun = gun("JunkMachineGun", near, enemy) })
wait(0.1)
fire({ gun = gun("JunkMachineGun", near, enemy) })
wait(0.1)
assert(#rolls() == 1 and rolls()[1].at == right.Position, "One mech still fires, and the other one stopped")
table.clear(heard)
wait(0.3)
assert(#rolls() == 1 and rolls()[1].at == near)
table.clear(heard)
wait(1)
assert(#heard == 0, "It rolls away again and again")
assert(fire({ gun = rail }, { gun = gun("JunkCannon") }) == 2)
wait(1)
assert(#rolls() == 0, "Only a machine gun has that")

-- A gun of a high set has its voice on top, and a fast one only now and then.
local special: string? = nil
for id in Sets.of do
	if GameSound.fire(id) == "MachineGun" and GameSound.voice(id, false) then
		special = id
	end
end
assert(special, "No set has a machine gun")
local loudest = gun(special)
assert(fire({ gun = loudest }) == 2 and heard[1].volume < list.MachineGun.takes[1].volume)
assert(
	fire({ gun = loudest }) == 1 and heard[1].volume == list.MachineGun.takes[1].volume,
	"It is quieter without its voice"
)
wait(GameSound.VOICE_GAP)
assert(fire({ gun = loudest }) == 2)
-- Its hit has a voice too, also right after the shot.
table.clear(heard)
sounds.voiced("Burst", special, loudest, true, near)
assert(#heard == 2 and heard[2].name == GameSound.voice(special, true), "The blast has no voice after the shot")
-- So does the hit of every gun of a high set.
for id in Sets.of do
	local voice = GameSound.voice(id, true)
	if voice and GameSound.fire(id) and GameSound.isVoice(voice) then
		wait(1)
		table.clear(heard)
		sounds.hit({}, near, 50, id)
		assert(heard[2] and heard[2].name == voice, `The hit of {id} has no voice`)
	end
end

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
spot = Vector3.new(50, 0, 0)
frames(2, thrust)
assert(#heard == 1, "A loop starts again and again")
assert(math.abs(thrusts[1].Volume - full_volume) < 1e-6 and thrusts[1].Parent.WorldPosition == spot)
frames(0.6)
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
sounds.play("CrateRattle")
sounds.stop("CrateRattle")
assert(playing("CrateRattle")[1].FadesTo == 0)
print("ok: every sound has a file, a place and a use, and loops end by themselves")

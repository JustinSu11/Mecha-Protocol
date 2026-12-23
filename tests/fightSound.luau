--!strict
-- The sounds of a fight. Justin on 2026-12-22, after hearing two versions of each: "I like roblox for cannon and sonniss for
-- everything else." So the cannon plays recordings from the Creator Store, and the railgun, the machine gun and a hit on
-- metal play files of our own.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local FightSound = require("../src/shared/FightSound")
local Parts = require("../src/shared/Parts")
local Vector3 = roblox.Vector3

local list = FightSound.list
assert(#list.Cannon.takes == 1 and #list.Cannon.takes[1] == 6, "The cannon he heard has six recordings")
for _, layer in list.Cannon.takes[1] do
	assert(layer.asset > 0, "The cannon's recordings are in the Creator Store already")
	assert(layer.hold and layer.fade, "A recording that isn't cut goes on long after the shot")
end
assert(#list.Railgun.takes == 1 and #list.Hit.takes == 1 and #list.MachineGun.takes == 4)

-- Only the guns whose sound he picked are heard. Every grade and design of them is.
local junkRange: { [string]: number } = {}
for id, part in Parts.list do
	local job = Parts.jobs[id]
	local hasSound = job == "Railgun" or job == "Cannon" or job == "MachineGun"
	assert((FightSound.of(id) ~= nil) == hasSound, `{id} has the wrong sound`)
	if part.gun and hasSound and id == `Junk{job}` then
		junkRange[job] = part.gun.range
	end
end
-- The ranges of the weapon roster in docs/DESIGN.md: a pilot hears what can hit them.
assert(list.Railgun.farthest == 3500 and list.Cannon.farthest == 2000 and list.MachineGun.farthest == 1200)
for name, range in junkRange do
	assert(range <= 3500 and list[name :: FightSound.Name].farthest >= range, `{name} hits from out of hearing`)
end
-- Four machine guns fire every 0.15 seconds each, and a shot lasts 0.34 seconds. None of them cuts another off.
assert(list.MachineGun.most >= 4 / 0.15 * 0.34)

-- A harder hit is louder, and one bullet is still heard.
assert(
	FightSound.hit(300) > FightSound.hit(120) and FightSound.hit(120) == 1 and FightSound.hit(120) > FightSound.hit(9)
)
assert(FightSound.hit(0) > 0 and FightSound.hit(100000) <= 1.5)

-- Play the client's part without Studio.
local clock = 0
local later: { { at: number, run: () -> () } } = {}
local heard: { { id: string, from: number, volume: number, speed: number, far: number, at: any } } = {}
local shots: ((any) -> ())? = nil
local function made(class: string)
	local new: { [string]: any } = { ClassName = class }
	function new.IsA(_, name)
		return name == class
	end
	function new.Play()
		if class == "Sound" then
			table.insert(heard, {
				id = new.SoundId,
				from = new.TimePosition,
				volume = new.Volume,
				speed = new.PlaybackSpeed,
				far = new.RollOffMaxDistance,
				at = new.Parent.WorldPosition,
			})
		end
	end
	function new.Stop() end
	function new.Cancel() end
	return new
end
local event = made("UnreliableRemoteEvent")
event.OnClientEvent = {
	Connect = function(_, run)
		shots = run
	end,
}
local uploaded = table.clone(FightSound)
uploaded.list = {
	Railgun = { takes = { { { asset = 1, volume = 0.5 } } }, farthest = 3500, most = 4 },
	Cannon = list.Cannon,
	MachineGun = {
		takes = { { { asset = 11, volume = 0.2 } }, { { asset = 12, volume = 0.2 } } },
		farthest = 1200,
		most = 12,
	},
	Hit = { takes = { { { asset = 2, volume = 0.4 } } }, farthest = 1000, most = 8 },
}
local function client(sounds: typeof(FightSound)): any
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
		SoundService = {
			FindFirstChild = function()
				return nil
			end,
		},
		TweenService = {
			Create = function()
				return made("Tween")
			end,
		},
	}
	local loaded: any = luau.load(fs.readFile("src/client/FightSounds.luau"), {
		environment = {
			game = {
				GetService = function(_, name)
					return services[name]
				end,
			},
			require = function(name)
				return if name == "FightSound" then sounds else {}
			end,
			workspace = { CurrentCamera = { CFrame = { Position = Vector3.zero } }, Terrain = {} },
			Instance = { new = made },
			TweenInfo = { new = function() end },
			Enum = {
				RollOffMode = { InverseTapered = 1 },
				EasingDirection = { Out = 1 },
				EasingStyle = { Exponential = 1 },
			},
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
				delay = function(seconds, run)
					table.insert(later, { at = clock + seconds, run = run })
				end,
			},
		},
	})()
	loaded.start()
	return loaded
end
local function wait(seconds: number)
	clock += seconds
	for index = #later, 1, -1 do
		if later[index].at <= clock then
			table.remove(later, index).run()
		end
	end
end
local function fire(...: any)
	table.clear(heard)
	assert(shots, "Nothing listens to the shots")({ ... })
	return #heard
end

-- Until the files are uploaded, everything but the cannon is silent, and nothing asks for asset 0.
client(FightSound)
local near = Vector3.new(0, 0, -200)
local function gun(name: string, at: any?): any
	return { Name = name, Position = at or near }
end
assert(fire({ gun = gun("JunkCannon") }) == 4, "The echo and the breech come after the shot")
wait(1)
assert(#heard == 6, "The cannon lost a recording")
for index, each in heard do
	assert(each.id ~= "rbxassetid://0" and each.at == near, `Layer {index} plays nothing, or somewhere else`)
end
if list.Railgun.takes[1][1].asset == 0 then
	assert(fire({ gun = gun("JunkRailgun") }) == 0, "It asks for a file that isn't there")
end

local sounds = client(uploaded)
-- One shot is heard once, also when it goes on through a part it broke.
local rail = gun("JunkRailgun")
assert(fire({ gun = rail }, { gun = rail }) == 1 and heard[1].id == "rbxassetid://1")
assert(fire({ gun = rail }, { gun = gun("JunkRailgun") }) == 2, "Two guns are two shots")
assert(fire({ gun = gun("JunkMortar") }) == 0 and fire({}) == 0)
-- A machine gun doesn't repeat one recording.
local rivet = gun("JunkMachineGun")
fire({ gun = rivet })
local first = heard[1].id
fire({ gun = rivet })
assert(heard[1].id ~= first, "The same recording twice in a row")
-- Out of hearing, nothing plays.
assert(fire({ gun = gun("JunkMachineGun", Vector3.new(1300, 0, 0)) }) == 0)
assert(fire({ gun = gun("JunkRailgun", Vector3.new(1300, 0, 0)) }) == 1)
-- A shot that comes before the last one's echo doesn't get that echo too.
local cannon = gun("JunkCannon")
for _ = 1, list.Cannon.most + 1 do
	fire({ gun = cannon })
end
table.clear(heard)
wait(1)
assert(#heard == 2 * list.Cannon.most, "An echo played for a shot that was cut off")

-- Four machine guns on one mech are heard as separate hits, and a harder hit always gets through.
local target, other = {}, {}
table.clear(heard)
for _ = 1, 27 do
	clock += 1 / 27
	sounds.hit(target, near, 9)
end
assert(#heard >= 5 and #heard <= 13, `{#heard} hits in a second`)
sounds.hit(target, near, 9)
table.clear(heard)
sounds.hit(target, near, 120)
sounds.hit(other, near, 9)
assert(#heard == 2 and heard[1].volume > heard[2].volume, "A cannon's hit got lost under a machine gun's")
print("ok: guns and hits are heard")

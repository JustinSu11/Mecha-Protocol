-- A cloaking part at work, with the real server code. Mechs, the clock and the frames are stand-ins. The numbers and the
-- ways it ends are those of "Ability parts" in docs/DESIGN.md.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Ability = require("../src/shared/Ability")
local Energy = require("../src/shared/Energy")
local Parts = require("../src/shared/Parts")

local clock = 100
local beats: { () -> () } = {}
-- When each mech last took damage.
local hitAt: { [any]: number } = {}
local modules: { [string]: any } = {}
modules.MechHealth = {
	hitSince = function(mech: any, time: number)
		return (hitAt[mech] or 0) > time
	end,
	enemiesOf = function()
		return {}
	end,
}
modules.MoveGuard = {}
modules.Practice = {}
local services: { [string]: any } = {
	ReplicatedStorage = { Shared = { Ability = Ability, Energy = Energy, Parts = Parts } },
	RunService = {
		Heartbeat = {
			Connect = function(_, run)
				table.insert(beats, run)
				return {
					Disconnect = function()
						table.remove(beats, table.find(beats, run))
					end,
				}
			end,
		},
	},
}
local function load(name: string): any
	if not modules[name] then
		modules[name] = luau.load(fs.readFile(`src/server/{name}.luau`), {
			debugName = name,
			environment = {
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
				require = function(module: any)
					return if type(module) == "string" then load(module) else module
				end,
				typeof = type,
				workspace = {
					GetServerTimeNow = function()
						return clock
					end,
				},
				os = {
					clock = function()
						return clock
					end,
				},
			},
		})()
	end
	return modules[name]
end
local Abilities = load("Abilities")

local function mechWith(id: string): (any, any)
	local attributes: { [string]: any } = { Armed = true }
	local mech: any = {}
	local block: any = { Name = id, Parent = mech }
	function mech.GetChildren()
		return if block.Parent == mech then { block } else {}
	end
	function mech.GetAttribute(_, name: string)
		return attributes[name]
	end
	function mech.SetAttribute(_, name: string, value)
		attributes[name] = value
	end
	return mech, block
end

-- Frames of a sixtieth of a second go by.
local FRAME = 1 / 60
local function wait(seconds: number)
	for _ = 1, math.floor(seconds / FRAME + 0.5) do
		clock += FRAME
		for _, run in table.clone(beats) do
			run()
		end
	end
end
local function isOn(mech: any): boolean
	return mech:GetAttribute("Cloaked") == true
end
-- A new mech with a cloak that has just gone on, half a second ago.
local function cloaked(): (any, any)
	wait(20)
	local mech, block = mechWith("JunkCloak")
	Abilities.use(mech)
	wait(0.5)
	assert(isOn(mech), "It doesn't cloak")
	return mech, block
end
-- It ended just now: it can be seen, the wait of 10 s starts now, and nothing goes on running.
local function ended(mech: any, how: string)
	assert(not isOn(mech) and mech:GetAttribute("CloakSeen") == nil, `Still cloaked after {how}`)
	local ready = mech:GetAttribute("AbilityReadyAt")
	assert(ready and math.abs(ready - clock - 10) < 0.2, `After {how} it is ready {ready and ready - clock} s later`)
	assert(#beats == 0, `Something goes on after {how}`)
end

-- On: hidden, seen as a shimmer within 200 studs, and the energy runs out: all of it in 15.5 s.
local mech = mechWith("JunkCloak")
local told = 0
local setAttribute = mech.SetAttribute
function mech.SetAttribute(self, name: string, value)
	setAttribute(self, name, value)
	told += if name == "EnergySpentAt" then 1 else 0
end
local began = clock
Abilities.use(mech)
assert(isOn(mech) and mech:GetAttribute("CloakSeen") == 200)
told = 0
wait(1)
assert(told >= 8 and told <= 11, `The players hear of the energy {told} times a second`)
local left = mech:GetAttribute("EnergyLeft")
assert(math.abs(left - (100 - 100 / 15.5)) < 1, `After a second {left} energy is left`)
assert(Energy.of(mech, clock) <= left + 1e-9, "The energy refills while it is on")
wait(14.3)
assert(isOn(mech), "It ran out before 15.5 s")
wait(0.5)
assert(clock - began > 15.5 and mech:GetAttribute("EnergyLeft") == 0, "The energy isn't used up")
assert(not isOn(mech), "It stays on without energy")
local ready = mech:GetAttribute("AbilityReadyAt")
assert(ready >= began + 25.5 - 1e-6 and ready <= began + 25.7, `Ready {ready - began} s after it went on`)
-- It counts no use: that is how the devices know of a blink or an EMP.
assert(mech:GetAttribute("AbilityUses") == nil)
-- The wait starts at the end: just before it is over nothing happens, and then it works.
clock = ready - 0.1
Abilities.use(mech)
assert(not isOn(mech), "It worked again before 10 s were over")
clock = ready
Abilities.use(mech)
assert(isOn(mech), "It doesn't work again after 10 s")
-- It refills as ever once it is off: from empty, 0.3 s of quiet and then 10 a second.
assert(math.abs(mech:GetAttribute("EnergyLeft") - 97) < 2, "The pool didn't refill while it waited")
Abilities.use(mech)

-- The same key switches it off. Then it waits, and a third press does nothing.
mech = cloaked()
Abilities.use(mech)
ended(mech, "the key")
local energy = mech:GetAttribute("EnergyLeft")
Abilities.use(mech)
assert(not isOn(mech), "Three presses in a row cloak twice")
wait(5)
assert(mech:GetAttribute("EnergyLeft") == energy, "It goes on draining after it was switched off")

-- A shot, a punch and a cut all pay with weapon energy, as Weapons and Blades write it.
mech = cloaked()
-- Roblox's clock has moved on by the time the shot comes in.
clock += 0.001
mech:SetAttribute("EnergyLeft", mech:GetAttribute("EnergyLeft") - 2)
mech:SetAttribute("EnergySpentAt", clock)
wait(FRAME)
ended(mech, "an attack")

-- Damage ends it, but damage from before it went on doesn't.
mech = cloaked()
hitAt[mech] = clock
wait(FRAME)
ended(mech, "damage")
wait(10.1)
Abilities.use(mech)
wait(1)
assert(isOn(mech), "Old damage ended a new cloak")
Abilities.use(mech)

-- An EMP jams it. While jammed it doesn't start, and it stays ready.
mech = cloaked()
mech:SetAttribute("JammedUntil", clock + 3)
wait(FRAME)
ended(mech, "an EMP")
local jammed = mechWith("JunkCloak")
jammed:SetAttribute("JammedUntil", clock + 3)
Abilities.use(jammed)
assert(not isOn(jammed) and jammed:GetAttribute("AbilityReadyAt") == nil, "A jammed mech used its cloak up")
wait(3)
Abilities.use(jammed)
assert(isOn(jammed), "It doesn't work after the jam")
Abilities.use(jammed)

local block
mech, block = cloaked()
block.Parent = nil
wait(FRAME)
ended(mech, "the part broke off")
wait(10.1)
Abilities.use(mech)
assert(not isOn(mech), "A part that broke off still works")

mech = cloaked()
mech:SetAttribute("Armed", false)
wait(FRAME)
ended(mech, "the fight")
wait(10.1)
Abilities.use(mech)
assert(not isOn(mech), "It works outside of fights")

-- A new fight starts with a full pool, such as on the way into a practice arena.
mech = cloaked()
Energy.refill(mech)
wait(FRAME)
ended(mech, "a new fight")

-- A mech that is destroyed loses its parts. Nothing of its cloak goes on.
mech, block = cloaked()
block.Parent = nil
hitAt[mech] = nil
wait(FRAME)
assert(#beats == 0, "The cloak of a destroyed mech goes on")

-- With less than a second of energy it doesn't start, and stays ready. With more it does, and lasts that long.
for _, seconds in { 0.9, 1.1, 5 } do
	local tired = mechWith("JunkCloak")
	tired:SetAttribute("EnergyLeft", 100 / 15.5 * seconds)
	tired:SetAttribute("EnergySpentAt", clock)
	Abilities.use(tired)
	assert(isOn(tired) == (seconds >= 1), `With {seconds} s of energy it is {if isOn(tired) then "on" else "off"}`)
	if seconds < 1 then
		assert(tired:GetAttribute("AbilityReadyAt") == nil, "A cloak that didn't start has to wait")
	else
		wait(seconds - 0.2)
		assert(isOn(tired))
		wait(0.4)
		assert(not isOn(tired), `{seconds} s of energy lasted longer`)
	end
end

-- A higher grade lasts longer, and "Deep cloak" is only seen from half as far.
wait(20)
local deep = mechWith("RiotCloak")
Abilities.use(deep)
assert(deep:GetAttribute("CloakSeen") == 100)
wait(15.5 * 1.15 - 0.3)
assert(isOn(deep), "A Riot-Grade cloak lasts too short")
wait(0.6)
assert(not isOn(deep), "A Riot-Grade cloak lasts too long")

print("ok: a cloak drains the energy in 15.5 s, ends in every way it should and then waits 10 s")

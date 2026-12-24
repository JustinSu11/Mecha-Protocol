--!strict
local Parts = require("../src/shared/Parts")

local missile, seeker = Parts.list.JunkMissile.gun, Parts.list.JunkSeeker.gun
local rivet, cannon = Parts.list.JunkMachineGun.gun, Parts.list.JunkCannon.gun
assert(missile and seeker and rivet and cannon)
-- A missile needs a lock that everyone sees, and fires every 4 seconds with it.
assert(missile.charge == 1.5 and missile.cooldown + missile.charge == 4 and missile.seek == 12)
-- A seeker needs no lock, and pays for its aim with half a machine gun's damage and less reach.
assert(not seeker.charge and seeker.seek == 8 and seeker.range < rivet.range)
local share = (seeker.damage / seeker.cooldown) / (rivet.damage / rivet.cooldown)
assert(share == 0.5, `A seeker deals {share} of a machine gun's damage`)
-- A missile deals less over time than a cannon, which has to be aimed.
assert(missile.damage / 4 < cannon.damage / cannon.cooldown)

-- A faster lock doesn't change how often a missile fires, and the other styles keep the lock.
local fast, heavy = Parts.list.SalvageMissile.gun, Parts.list.StreetMissile.gun
assert(fast and fast.charge == 0.8 and math.abs(fast.cooldown + fast.charge - 4) < 1e-9)
assert(heavy and heavy.charge == 1.5 and math.abs(heavy.cooldown + heavy.charge - 5) < 1e-9)
-- Guns that charge because of their style still fire as often as the plain one.
local charger = Parts.list.StreetCannon.gun
assert(charger and charger.charge == 1.5 and charger.cooldown == 1)
-- Only these two types turn their shots.
for id, part in Parts.list do
	local job = Parts.jobs[id]
	assert((part.gun ~= nil and part.gun.seek ~= nil) == (job == "Missile" or job == "Seeker"), id)
end
print("ok: missiles lock and seekers don't, and both pay for their aim")

-- Neither locks a cloaked mech, with the real Weapons. Mechs and the world are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local now = 100
local enemy: any, shotAt: any
local modules: { [string]: any } = {
	["src/server/MechHealth"] = {
		hasPassive = function()
			return false
		end,
		enemiesOf = function()
			return { enemy }
		end,
		hit = function()
			return 0, 0
		end,
	},
	["src/server/Practice"] = {
		limit = function(_, _, path)
			return path
		end,
	},
}
-- A straight shot hits `shotAt`, if anything, and the ray that seeks hits the enemy. The ground is under every mech.
local world = {
	Raycast = function(_, from: any, ray: any)
		if ray.Unit.Y < -0.99 then
			return {}
		end
		local at = enemy:GetBoundingBox().Position
		local toward = (at - from).Unit:Dot(ray.Unit) > 0.99999
		local hit = if toward then enemy else shotAt
		if not hit then
			return nil
		end
		local block = {
			Parent = hit,
			GetAttribute = function(_, name: string)
				return if name == "Index" then 1 else nil
			end,
		}
		return { Instance = block, Position = at, Distance = (at - from).Magnitude }
	end,
	GetServerTimeNow = function()
		return now
	end,
}
local function folder(path: string): any
	return setmetatable({}, {
		__index = function(_, name: string)
			return { path = `{path}/{name}` }
		end,
	})
end
local function load(path: string): any
	if modules[path] == nil then
		modules[path] = luau.load(fs.readFile(`{path}.luau`), {
			debugName = path,
			environment = setmetatable({
				game = {
					GetService = function(_, name: string)
						return if name == "ReplicatedStorage" then { Shared = folder("src/shared") } else {}
					end,
				},
				script = { Parent = folder("src/server") },
				require = function(module: any)
					return load(if type(module) == "string" then `src/shared/{string.sub(module, 3)}` else module.path)
				end,
				workspace = world,
				os = {
					clock = function()
						return now
					end,
				},
				task = { spawn = function() end, delay = function() end },
				typeof = type,
				CFrame = CFrame,
				Vector3 = Vector3,
				Enum = roblox.Enum,
				RaycastParams = {
					new = function()
						return {}
					end,
				},
				Random = {
					new = function()
						return {
							NextNumber = function()
								return 0.5
							end,
						}
					end,
				},
			}, { __index = getfenv() }),
		})()
	end
	return modules[path]
end
local Weapons = load("src/server/Weapons")

local function thing(attributes: { [string]: any }): any
	local made: any = {}
	function made.GetAttribute(_, name: string)
		return attributes[name]
	end
	function made.SetAttribute(_, name: string, value)
		attributes[name] = value
	end
	return made
end
-- What `id` fires when its pilot aims straight ahead, with the enemy a few degrees off the aim or right on it. A
-- missile's trigger is held until it has its lock.
local function fire(id: string, isCloaked: boolean, isAimedAt: boolean): any
	now += 100
	enemy = thing({ Cloaked = isCloaked or nil })
	function enemy.IsA()
		return true
	end
	local at = Vector3.new(if isAimedAt then 0 else 30, 0, -600)
	function enemy.GetBoundingBox()
		return CFrame.new(at), Vector3.new(40, 100, 40)
	end
	shotAt = if isAimedAt then enemy else nil
	local mech = thing({ Armed = true })
	mech.Destroying = { Once = function() end }
	local block = thing({ Reach = 180, Index = 1 })
	block.Name, block.Parent = id, mech
	block.CFrame, block.Position, block.Size = CFrame.new(), Vector3.zero, Vector3.new(10, 10, 30)
	function block.IsA()
		return true
	end
	function mech.GetChildren()
		return { block }
	end
	function mech.GetBoundingBox()
		return CFrame.new(), Vector3.new(60, 100, 40)
	end
	local press = now
	local shots = Weapons.fire(mech, Vector3.new(0, 0, -800), press)
	for _ = 1, 30 do
		if #shots > 0 then
			break
		end
		now += 0.1
		shots = Weapons.fire(mech, Vector3.new(0, 0, -800), press)
	end
	assert(#shots == 1, `{id} fired {#shots} shots`)
	return shots[1]
end

local seen = fire("JunkSeeker", false, false)
assert(seen.to.X > 20, "A seeker doesn't turn onto a mech next to the aim")
local hidden = fire("JunkSeeker", true, false)
assert(math.abs(hidden.to.X) < 1e-3, "A seeker turned onto a cloaked mech")
assert(fire("JunkMissile", false, false).chases, "A missile doesn't lock a mech next to the aim")
assert(not fire("JunkMissile", true, false).chases, "A missile locked a cloaked mech next to the aim")
assert(fire("JunkMissile", false, true).chases, "A missile doesn't lock the mech it is aimed at")
assert(not fire("JunkMissile", true, true).chases, "A missile locked a cloaked mech that it is aimed at")
print("ok: neither locks a cloaked mech")

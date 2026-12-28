--!strict
-- A flak shell bursts when it comes within 50 studs of an enemy mech that is off the ground (docs/DESIGN.md, the flak
-- guns), also when that mech is one of the biggest, 330 studs from front to back. Real Weapons; mechs and the world
-- are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local now = 100
local enemy: any
-- The enemy is one block in the air, 330 studs each way, with its middle 1,000 studs ahead.
local MIDDLE, SIZE = Vector3.new(0, 500, -1000), Vector3.new(330, 330, 330)
local block: any
local damaged = 0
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
		hitPart = function(_, _, amount: number)
			damaged += amount
			return amount, 0
		end,
		boxes = function()
			return { { index = 1, frame = block.CFrame, size = block.Size } }
		end,
	},
	["src/server/Practice"] = {
		limit = function(_, _, path)
			return path
		end,
	},
}
-- Shots fired level at the enemy's height stop on its front. Nothing is under it, so it is in the air.
local world = {
	Raycast = function(_, from: any, ray: any)
		local front = MIDDLE.Z + SIZE.Z / 2
		if ray.Unit.Z > -0.99 or from.Z + ray.Z > front then
			return nil
		end
		local at = Vector3.new(from.X, from.Y, front)
		return { Instance = block, Position = at, Distance = (at - from).Magnitude }
	end,
	GetPartBoundsInRadius = function(_, at: any, radius: number)
		return if at.Z - (MIDDLE.Z + SIZE.Z / 2) <= radius then { block } else {}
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
				OverlapParams = {
					new = function()
						return {}
					end,
				},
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
	function made.IsA()
		return true
	end
	return made
end

enemy = thing({})
block = thing({ Index = 1 })
block.Name, block.Parent = "JunkCube", enemy
block.CFrame, block.Position, block.Size = CFrame.new(MIDDLE), MIDDLE, SIZE
function enemy.GetChildren()
	return { block }
end
function enemy.GetBoundingBox()
	return CFrame.new(MIDDLE), SIZE
end

local mech = thing({ Armed = true })
mech.Parent = {}
mech.Destroying = { Once = function() end }
local gun = thing({ Reach = 180, Index = 1 })
gun.Name, gun.Parent = "JunkFlak", mech
gun.CFrame, gun.Position, gun.Size = CFrame.new(0, 500, 0), Vector3.new(0, 500, 0), Vector3.new(10, 10, 30)
-- It stands on the ground, so it may fire flak.
function mech.GetChildren()
	return { gun }
end
function mech.GetBoundingBox()
	return CFrame.new(0, 500, 0), Vector3.new(60, 100, 40)
end
local ground = world.Raycast
world.Raycast = function(self: any, from: any, ray: any)
	if ray.Unit.Y < -0.99 and from.Z > -500 then
		return {} :: any
	end
	return ground(self, from, ray)
end

local shots = Weapons.fire(mech, Vector3.new(0, 500, -1000), 1)
assert(#shots == 1, `The flak gun fired {#shots} shots`)
assert(shots[1].bursts, "A shell that hits the front of a giant in the air doesn't burst")
assert(damaged > 0, "The burst doesn't damage the giant")
print("ok: flak bursts on the front of a giant in the air")

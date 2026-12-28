--!strict
-- A railgun is inaccurate while its mech is off the ground, from "A railgun is inaccurate in the air" in docs/DESIGN.md:
-- off the ground means its lowest point is more than 25 studs over what is under it, and then a shot lands up to 3
-- degrees off the aim. On the ground it is exact. Machine guns spread as they did, in the air too. The real weapon code
-- fires at the sky over a flat ground.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3, Instance = roblox.CFrame, roblox.Vector3, roblox.Instance

-- Lune's models don't have this event.
roblox.implementProperty("Instance", "Destroying", function()
	return { Once = function() end }
end)

local now = 100
local random = 0
local world = {
	-- The ground is at height 0. Nothing else is in the way of a shot.
	Raycast = function(_, from, way)
		return if way.X == 0 and way.Z == 0 and from.Y + way.Y <= 0 then {} else nil
	end,
	GetServerTimeNow = function()
		return now
	end,
}
local environment: { [string]: any } = {
	Vector3 = Vector3,
	CFrame = CFrame,
	workspace = world,
	RaycastParams = {
		new = function()
			return {}
		end,
	},
	Random = {
		new = function()
			return {
				NextNumber = function()
					-- The same numbers on every run, spread from 0 to 1.
					random = (random * 16807 + 1) % 2147483647
					return random / 2147483647
				end,
			}
		end,
	},
	Enum = { RaycastFilterType = { Exclude = 1 } },
	os = {
		clock = function()
			return now
		end,
	},
	script = { Parent = { MechHealth = "MechHealth", Practice = "Practice" } },
	game = {
		GetService = function()
			return { Shared = setmetatable({}, {
				__index = function(_, name)
					return `./{name}`
				end,
			}) }
		end,
	},
}
local loaded: { [string]: any } = {
	MechHealth = {
		hasPassive = function()
			return false
		end,
	},
	Practice = {
		limit = function(_, _, path)
			return path
		end,
	},
}
function environment.require(name: string): any
	if not loaded[name] then
		local path = `src/shared/{string.sub(name, 3)}.luau`
		loaded[name] = luau.load(fs.readFile(path), { environment = environment })()
	end
	return loaded[name]
end
local Weapons = luau.load(fs.readFile("src/server/Weapons.luau"), { environment = environment })()

-- A mech with one gun, whose lowest point is `gap` studs over the ground.
local function gunner(id: string, gap: number): any
	local mech = Instance.new("Model")
	mech:SetAttribute("Armed", true)
	for index, part in { { "JunkCube", 0, 40 }, { id, 25, 10 } } do
		local block = Instance.new("Part")
		block.Name = part[1] :: string
		block.Size = Vector3.new(10, part[3] :: number, 10)
		block.CFrame = CFrame.new(0, gap + 20 + (part[2] :: number), 0)
		-- Lune doesn't work the position out from the frame, as Roblox does.
		block.Position = block.CFrame.Position
		block:SetAttribute("Index", index)
		block:SetAttribute("Reach", 180)
		block.Parent = mech
	end
	return mech
end

local press = 0
-- How far each of `shots` shots of one gun lands off the aim, in degrees, and which way: right and up.
local function fire(id: string, gap: number, shots: number, pause: number): { { off: number, x: number, y: number } }
	local mech, landed = gunner(id, gap), {}
	press += 1
	now += 100
	for _ = 1, shots do
		-- Far ahead and level with the gun, so the shot's own line is the aim.
		local gun = mech:FindFirstChild(id)
		local aim = gun.CFrame.Position + Vector3.new(0, 0, -100000)
		mech:SetAttribute("EnergyLeft", nil)
		mech:SetAttribute("EnergySpentAt", nil)
		gun:SetAttribute("ReadyAt", nil)
		local fired = Weapons.fire(mech, aim, press)
		-- A railgun may need its charge first.
		while #fired == 0 do
			now += 0.1
			fired = Weapons.fire(mech, aim, press)
		end
		local way = (fired[1].to - fired[1].from).Unit
		local off = math.deg(math.atan2(math.sqrt(way.X ^ 2 + way.Y ^ 2), -way.Z))
		table.insert(landed, { off = off, x = way.X, y = way.Y })
		now += pause
	end
	return landed
end

-- Exact on the ground, also just low enough to still count as on it.
for _, gap in { 0, 15, 24.9 } do
	for _, shot in fire("JunkRailgun", gap, 50, 10) do
		assert(shot.off < 0.01, `A railgun {gap} studs up is {shot.off} degrees off`)
	end
end

-- In the air it strays, never more than 3 degrees, all over that circle.
for _, gap in { 25.1, 500 } do
	local most, left, right, down, up = 0, 0, 0, 0, 0
	for _, shot in fire("JunkRailgun", gap, 500, 10) do
		assert(shot.off <= 3.001, `A railgun {gap} studs up is {shot.off} degrees off`)
		most = math.max(most, shot.off)
		left, right = math.min(left, shot.x), math.max(right, shot.x)
		down, up = math.min(down, shot.y), math.max(up, shot.y)
	end
	local wide = math.sin(math.rad(2.5))
	assert(most > 2.9, `In the air a railgun only strays {most} degrees`)
	assert(left < -wide and right > wide and down < -wide and up > wide, "The shots land all around the aim")
end

-- A machine gun doesn't care: the first shot is exact in the air, and held fire spreads up to 1.5 degrees as on the
-- ground, the number from Robocraft's last version.
local function heldFire(gap: number): { { off: number, x: number, y: number } }
	random = 0
	return fire("JunkMachineGun", gap, 40, 0.15)
end
local standing, flying = heldFire(0), heldFire(500)
assert(flying[1].off < 0.01, "The first machine gun shot goes where the crosshair points")
local widest = 0
for index, shot in flying do
	assert(math.abs(shot.off - standing[index].off) < 0.01, "A machine gun spreads the same in the air")
	widest = math.max(widest, shot.off)
end
assert(widest > 1.4 and widest <= 1.501, `Held machine gun fire strays {widest} degrees`)

print("ok: railguns are exact on the ground and stray up to 3 degrees in the air")

--!strict
-- A shot hits the block that was under the crosshair. On the shooter's screen a mech is a moment behind, and its body
-- bounces and leans with every step, which the server knows nothing about. The real client code picks the spot on the
-- mech as the player sees it, the real remote takes it, and the shot flies through the mech as the server has it.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local Vector3, CFrame = roblox.Vector3, roblox.CFrame
type Box = { block: any, frame: any, size: any }

-- How far along a ray a box is, or nothing if it misses.
local function enters(from: any, way: any, box: Box): number?
	local at, along = box.frame:PointToObjectSpace(from), box.frame:VectorToObjectSpace(way)
	local first, last = 0, math.huge
	for _, axis in { "X", "Y", "Z" } do
		local half = box.size[axis] / 2
		if math.abs(along[axis]) < 1e-9 then
			if math.abs(at[axis]) > half then
				return nil
			end
			continue
		end
		local one, other = (-half - at[axis]) / along[axis], (half - at[axis]) / along[axis]
		first, last = math.max(first, math.min(one, other)), math.min(last, math.max(one, other))
	end
	return if first <= last then first else nil
end
local function cast(from: any, way: any, boxes: { Box }): (Box?, any)
	local best: Box?, nearest = nil, math.huge
	for _, box in boxes do
		local at = enters(from, way, box)
		if at and at < nearest then
			best, nearest = box, at
		end
	end
	return best, if best then from + way * nearest else nil
end

-- A lopsided mech of loose cubes, 10 studs each, and one long shared block.
local mechs = roblox.Instance.new("Folder")
mechs.Name = "Mechs"
local mech = roblox.Instance.new("Model")
mech.Name = "Enemy"
mech.Parent = mechs
local blocks: { any } = {}
local offsets: { any } = {}
local function add(x: number, y: number, z: number, size: any)
	local block = roblox.Instance.new("Part")
	block.Name = "JunkCube"
	block.Size = size
	block:SetAttribute("Index", #blocks + 1)
	block.Parent = mech
	table.insert(blocks, block)
	table.insert(offsets, CFrame.new(x, y, z))
end
for x = -2, 2 do
	for y = 0, 5 do
		if (x + y) % 3 ~= 0 then
			add(x * 10, y * 10, 0, Vector3.new(10, 10, 10))
		end
	end
end
add(0, 60, 0, Vector3.new(50, 10, 10))

-- The mech as one side has it: `root` is where it stands, and `moved` how its body moved away from rest.
local function pose(root: any, moved: any): { Box }
	local boxes: { Box } = {}
	for at, block in blocks do
		table.insert(boxes, { block = block, frame = root * moved * offsets[at], size = block.Size })
	end
	return boxes
end

local function anything(): any
	return setmetatable({}, {
		__index = function()
			return anything
		end,
	})
end
-- What the player sees, and the ray through the crosshair.
local seen: { Box } = {}
local eye, look = Vector3.zero, Vector3.zAxis
local camera = {
	ViewportSize = roblox.Vector2.new(1280, 720),
	ViewportPointToRay = function()
		return { Origin = eye, Direction = look }
	end,
}
local Trigger = luau.load(fs.readFile("src/client/Trigger.luau"), {
	environment = {
		game = {
			GetService = function()
				return {
					WaitForChild = function()
						return anything()
					end,
				}
			end,
		},
		script = { Parent = anything() },
		require = function()
			return {}
		end,
		workspace = {
			CurrentCamera = camera,
			Raycast = function(_, from: any, way: any)
				-- Each block stands where this screen shows it.
				for _, box in seen do
					box.block.CFrame = box.frame
				end
				local box, at = cast(from, way.Unit, seen)
				return if box and (at - from).Magnitude <= way.Magnitude
					then { Instance = box.block, Position = at }
					else nil
			end,
		},
		RaycastParams = {
			new = function()
				return {}
			end,
		},
		Enum = roblox.Enum,
		Vector3 = Vector3,
	},
})()

local fired: any = nil
local ask: (player: any, target: any, press: any, block: any, place: any) -> ()
local signal = {
	Connect = function() end,
}
local clock = 0
local Fire = luau.load(fs.readFile("src/server/Remotes/Fire.luau"), {
	environment = {
		game = {
			GetService = function()
				return { PlayerRemoving = signal, Shared = {} }
			end,
		},
		script = { Parent = { Parent = {} } },
		require = function()
			return {
				messages = function()
					return {}
				end,
				fire = function(_, target)
					fired = target
					return {}
				end,
				onPunch = function() end,
				onSpill = function() end,
				release = function() end,
			}
		end,
		Instance = {
			new = function(): any
				return {
					OnServerEvent = {
						Connect = function(_, run)
							ask = run
						end,
					},
					FireAllClients = function() end,
				}
			end,
		},
		os = {
			clock = function()
				clock += 1
				return clock
			end,
		},
		Vector3 = Vector3,
		-- Lune's own answers for its Roblox objects.
		typeof = typeof,
	},
})()
Fire.start(function()
	return mech
end)

local function send(target: any, block: any, place: any): any
	fired = nil
	ask({}, target, 1, block, place)
	return fired
end

-- The camera of a giant mech hangs 900 studs behind it, and the longest guns still reach 3,000 studs from the mech.
do
	eye, look = Vector3.zero, Vector3.zAxis
	local far = { Name = "Far", CFrame = CFrame.new(0, 0, 3600), Size = Vector3.one }
	seen = { { block = far :: any, frame = far.CFrame, size = Vector3.new(100, 100, 100) } }
	far.IsA = function()
		return false
	end
	local point = Trigger.aimPoint({ PrimaryPart = { Position = Vector3.new(0, 0, 900) } } :: any)
	assert(point and math.abs(point.Z - 3550) < 1, `The crosshair stops short of an enemy within range: {point}`)
end

math.randomseed(12)
local shots, right, alone = 0, 0, 0
for _ = 1, 2000 do
	-- 100 studs a second with a fifth of a second of lag, a step that drops the body and leans it, and a turning mech.
	local here = CFrame.new(math.random(-200, 200), 0, math.random(300, 900))
		* CFrame.Angles(0, math.random() * 2 * math.pi, 0)
	local behind = here * CFrame.new(0, 0, 20 * math.random())
	local step = CFrame.new(0, -3 * math.random(), 0) * CFrame.Angles(0, 0, math.rad(math.random(-4, 4)))
	seen = pose(behind, step)
	-- The player aims close to an edge of one cube, as far as they can see it.
	local box = seen[math.random(#seen)]
	local half = box.size / 2
	local spot = box.frame * Vector3.new(half.X - 0.5, (half.Y - 0.5) * (if math.random() < 0.5 then 1 else -1), 0)
	eye = Vector3.new(0, 80, 0)
	look = (spot - eye).Unit
	local under = cast(eye, look, seen)
	assert(under, "The player aims at the mech")
	local target, block, place = Trigger.aimPoint({})
	assert(block == under.block, "The device knows which block is under the crosshair")
	-- The server has the mech further on and upright, and its gun next to the camera.
	local there = pose(here, CFrame.identity)
	for _, other in there do
		other.block.CFrame = other.frame
	end
	local gun = Vector3.new(20, 60, 0)
	local before = cast(gun, (target - gun).Unit, there)
	alone += if before and before.block == block then 1 else 0
	local aim = send(target, block, place)
	local hit = cast(gun, (aim - gun).Unit, there)
	shots += 1
	-- Seen from the gun, another cube can stand in front. Then the shot rightly stops there.
	local wanted = there[table.find(blocks, block) :: number]
	local far = (aim - gun).Magnitude
	local inFront = false
	for _, other in there do
		local at = enters(gun, (aim - gun).Unit, other)
		inFront = inFront or (other ~= wanted and at ~= nil and at < far - 0.01)
	end
	if inFront then
		shots -= 1
	else
		right += if hit and hit.block == block then 1 else 0
	end
end
assert(shots > 1000, `Only {shots} shots had a free way`)
assert(right / shots > 0.99, `Only {right} of {shots} shots hit the block under the crosshair`)
assert(alone / 2000 < 0.8, "Without the block the test is too easy to tell")

-- What a device says is only taken if it fits.
local block = blocks[1]
block.CFrame = CFrame.new(0, 50, 500)
local target = Vector3.new(0, 50, 495)
local middle = Vector3.zero
assert(send(target, block, middle) == block.CFrame.Position, "A place on a block counts")
assert(send(target, nil, nil) == target, "Aiming at the ground needs no block")
assert(send(target, block, Vector3.new(0, 0, 40)) == target, "A place outside the block doesn't count")
assert(send(target, block, Vector3.new(0 / 0, 0, 0)) == target, "Nor does one that isn't a number")
assert(send(target, block, "here") == target and send(target, "JunkCube", middle) == target, "Nor another type")
assert(send(target + Vector3.xAxis * 500, block, middle) == target + Vector3.xAxis * 500, "Nor one far from the aim")
local loose = roblox.Instance.new("Part")
loose:SetAttribute("Index", 1)
assert(send(target, loose, middle) == target, "Nor a part that broke off")
print(`ok: {right} of {shots} shots near an edge hit the block under the crosshair, {alone} of 2000 without it`)

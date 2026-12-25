-- The honeycomb of a shield's bubble: a few tiles light up where a shot goes in, and all of them light up and shatter
-- when the shield breaks. Justin asked for that on 2026-12-25: "B with hexagonal pattern loke shields in frieren", and
-- "Yes, on hits too". The client's own code runs here on stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Settings = require("../src/shared/Settings")
local Vfx = require("../src/shared/Vfx")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local Honeycomb = luau.load(fs.readFile("src/shared/Honeycomb.luau"), {
	environment = setmetatable({ CFrame = CFrame, Vector3 = Vector3 }, { __index = getfenv() }),
})()

local random: any = {
	NextNumber = function(_, from, to)
		return from + (to - from) * math.random()
	end,
	NextInteger = function(_, from, to)
		return math.random(from, to)
	end,
}
local function anyWay(): any
	while true do
		local way = Vector3.new(random:NextNumber(-1, 1), random:NextNumber(-1, 1), random:NextNumber(-1, 1))
		if way.Magnitude > 0.1 and way.Magnitude < 1 then
			return way.Unit
		end
	end
end

for _, fine in { 3, 5 } do
	local tiles = Honeycomb.tiles(fine)
	-- A ball can't close with hexagons alone: exactly twelve tiles have five neighbors (Euler's formula).
	local fives, area = 0, 0
	for _, tile in tiles do
		local neighbors = 0
		for _, other in tiles do
			if other ~= tile and (other.way - tile.way).Magnitude < tile.size * 2.2 then
				neighbors += 1
			end
		end
		assert(neighbors == 5 or neighbors == 6, `A tile has {neighbors} neighbors`)
		fives += if neighbors == 5 then 1 else 0
		area += 1.5 * math.sqrt(3) * tile.size ^ 2
		assert(math.abs(tile.way.Magnitude - 1) < 1e-4 and math.abs(tile.up:Dot(tile.way)) < 1e-4, "A tile is crooked")
	end
	assert(fives == 12, `{fives} tiles have five neighbors`)
	-- Together they are as big as the bubble, so they neither leave holes nor lie on each other.
	assert(math.abs(area / (4 * math.pi) - 1) < 0.1, `The tiles cover {area / (4 * math.pi)} of the bubble`)
	for _ = 1, 300 do
		local way, nearest = anyWay(), math.huge
		for _, tile in tiles do
			nearest = math.min(nearest, (tile.way - way).Magnitude / tile.size)
		end
		assert(nearest < 1.15, "The honeycomb has a hole")
	end
end

-- What the pieces do. The sound of a breaking shield is loudest 0.2 seconds after the hit, so that is when it bursts.
assert(Honeycomb.BURSTS == 0.2)
local down = -Vector3.yAxis
local tiles = Honeycomb.tiles(5)
local pieces = Honeycomb.pieces(tiles, Vector3.xAxis, random)
assert(#pieces == #tiles)
local shards = 0
for _, piece in pieces do
	shards += if piece.isShard then 1 else 0
	assert(Honeycomb.shine(piece, 0.2) > 0.5, "A tile isn't lit yet when the bubble bursts")
	assert(piece.free >= 0.2 and piece.free <= 0.35, "A tile comes loose too early or too late")
	local held = Honeycomb.place(piece, piece.free - 1e-3, down)
	assert(math.abs(held.Position.Magnitude - 1) < 1e-4, "A tile leaves the bubble before it bursts")
	assert(held.LookVector:Dot(piece.tile.way) < -0.999, "A tile doesn't lie flat on the bubble")
	local early = Honeycomb.place(piece, piece.free + 0.1, down)
	assert(early.Position.Magnitude > 1, "A piece flies through the mech")
	assert(Honeycomb.shine(piece, 2) == 0, "A piece is still there two seconds later")
	-- It never just pops off.
	local before = 1
	for age = piece.free, piece.free + piece.lasts, 1 / 60 do
		local shows = Honeycomb.shine(piece, age)
		assert(shows <= before + 1e-6 and before - shows < 0.12, "A piece disappears at once")
		before = shows
	end
end
assert(shards > #pieces * 0.3 and shards < #pieces * 0.7, "Some tiles stay whole and others break into shards")
-- The light runs from the hit to the other side.
local first, last
for _, piece in pieces do
	first = if not first or piece.tile.way.X > first.tile.way.X then piece else first
	last = if not last or piece.tile.way.X < last.tile.way.X then piece else last
end
assert(Honeycomb.shine(first, 0.05) > 0.9 and Honeycomb.shine(last, 0.05) == 0, "The light doesn't start at the hit")

-- A hit lights up only what is around it, most of all right there.
for _ = 1, 20 do
	local way = anyWay()
	local count = 0
	for i, near in Honeycomb.near(tiles, way, 0.23) do
		count += 1
		assert(near.tile == tiles[i] and near.tile.way:Dot(way) > 0.7, "A tile far from the hit lights up")
		assert(near.strength > 0 and near.strength <= 1)
	end
	assert(count >= 7 and count < #tiles / 4, `{count} tiles light up`)
end

-- The client's side of it.
local now = 0
local world: { [any]: true } = {}
local runs: { () -> () } = {}
local function new(class: string): any
	local made: any = { ClassName = class, sets = 0 }
	world[made] = true
	function made:Destroy()
		world[self] = nil
		self.Parent = nil
		for item in table.clone(world) do
			if item.Parent == self then
				item:Destroy()
			end
		end
	end
	function made:FindFirstChildOfClass(wanted)
		for item in world do
			if item.Parent == self and item.ClassName == wanted then
				return item
			end
		end
		return nil
	end
	function made:Emit(count)
		self.count = count
	end
	return made
end
local function count(class: string): number
	local found = 0
	for item in world do
		found += if item.ClassName == class then 1 else 0
	end
	return found
end
local function names(): any
	return setmetatable({}, {
		__index = function(self, key)
			local value = names()
			rawset(self, key, value)
			return value
		end,
	})
end
local function pack(...)
	return { ... }
end
local function folder(items: any): any
	return {
		WaitForChild = function(_, name)
			return items[name]
		end,
	}
end
local enums = names()
enums.PreferredInput.Touch = "Touch"
local isLight, isSeen, played = false, true, {}
local gui = { ReducedMotionEnabled = false }
local services: { [string]: any } = {
	UserInputService = { PreferredInput = "Mouse" },
	GuiService = gui,
	ReplicatedStorage = folder({
		Shared = folder({
			FxImages = { Hexagon = "Hexagon", HexShard = "HexShard", Needle = "Needle" },
			Honeycomb = Honeycomb,
			Vfx = Vfx,
		}),
	}),
	RunService = {
		PreRender = {
			Connect = function(_, run)
				table.insert(runs, run)
				return {
					Disconnect = function()
						table.remove(runs, table.find(runs, run))
					end,
				}
			end,
		},
	},
}
local camera = { CFrame = CFrame.new(0, 0, 400) }
local Honeycombs = luau.load(fs.readFile("src/client/Honeycombs.luau"), {
	environment = setmetatable({
		require = function(module)
			return module
		end,
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = {
			Parent = folder({
				Bursts = {
					seen = function()
						return isSeen, isLight
					end,
					play = function(name)
						assert(Vfx.effects[name], `There is no effect {name}`)
						played[name] = (played[name] or 0) + 1
					end,
					facing = function() end,
					floor = function() end,
				},
				PlayerSettings = {
					flash = function(strength)
						return Settings.flash(strength, false)
					end,
				},
			}),
		},
		workspace = { CurrentCamera = camera },
		Instance = { new = new },
		os = {
			clock = function()
				return now
			end,
		},
		Random = {
			new = function()
				return random
			end,
		},
		Enum = enums,
		CFrame = CFrame,
		Vector3 = Vector3,
		Color3 = roblox.Color3,
		ColorSequence = { new = pack },
		NumberRange = { new = pack },
		NumberSequence = { new = pack },
		NumberSequenceKeypoint = { new = pack },
	}, { __index = getfenv() }),
})()
local function pass(seconds: number)
	for _ = 1, math.round(seconds * 60) do
		now += 1 / 60
		for _, run in table.clone(runs) do
			run()
		end
	end
end
local function newBubble(): any
	local bubble = new("Part")
	bubble.Parent = "workspace"
	bubble.Size = Vector3.one * 200
	bubble.CFrame = CFrame.new(50, 100, 0) * CFrame.Angles(0, 1, 0)
	bubble.Position = bubble.CFrame.Position
	bubble.Color = roblox.Color3.new(0, 0, 1)
	local joint = new("WeldConstraint")
	joint.Parent = bubble
	return bubble
end
local block: any = { Position = Vector3.new(50, 100, 0) }
function block.IsA()
	return true
end
local mech: any = {
	GetChildren = function()
		return { block }
	end,
	IsDescendantOf = function()
		return true
	end,
}

-- The bubble moves along with its mech until it bursts. An anchored bubble that is still joined to the mech would hold
-- the mech in place.
local bubble = newBubble()
Honeycombs.shatter(mech, bubble, Vector3.xAxis)
pass(0.15)
assert(not bubble.Anchored and count("WeldConstraint") == 1 and not played.ShieldBreak, "It bursts too early")
-- The tiles form a honeycomb: the hexagons of neighbors meet. In the picture, the corners of the hexagon are 84% of the
-- way from its middle to the edge of the picture.
local whereAt: { { at: any, side: number, along: any } } = {}
for item in world do
	if item.ClassName == "Beam" then
		local left, right = item.Attachment0.CFrame.Position, item.Attachment1.CFrame.Position
		local side = item.Width0 / 2 * 0.84 * math.cos(math.rad(30))
		table.insert(whereAt, { at = (left + right) / 2, side = side, along = (right - left).Unit })
	end
end
local gaps, widest, turned = 0, 0, 0
for _, one in whereAt do
	local nearest, gap, toIt = math.huge, 0, Vector3.zero
	for _, other in whereAt do
		local apart = (other.at - one.at).Magnitude
		if other ~= one and apart < nearest then
			nearest, gap, toIt = apart, apart - one.side - other.side, (other.at - one.at).Unit
		end
	end
	gaps += gap / nearest / #whereAt
	widest = math.max(widest, gap / nearest)
	local degrees = math.deg(math.acos(math.min(math.abs(one.along:Dot(toIt)), 1)))
	turned += if math.min(math.abs(degrees - 30), math.abs(degrees - 90)) < 12 then 0 else 1
end
assert(
	#whereAt > 100 and math.abs(gaps) < 0.05 and widest < 0.1,
	`The tiles are {gaps * 100}% apart, some {widest * 100}%`
)
-- They meet side to side, not corner to corner. The hexagon in the picture has a corner at its top, and Studio showed on
-- 2026-12-25 that Roblox lays the top of a picture along the beam. The twelve tiles with five sides never fit exactly.
assert(turned <= 12, `{turned} tiles are turned the wrong way`)
pass(0.1)
assert(bubble.Anchored and count("WeldConstraint") == 0, "The bubble holds its mech")
assert(played.ShieldBreak == 1 and count("ParticleEmitter") == 1, "It bursts without a flash or sparks")
assert(count("Beam") == #tiles, `{count("Beam")} tiles of {#tiles} show`)
pass(0.4)
local whole, broken = 0, 0
for item in world do
	if item.ClassName == "Beam" then
		whole += if item.Texture == "Hexagon" then 1 else 0
		broken += if item.Texture == "HexShard" then 1 else 0
		-- The ends of a beam are as far apart as it is wide, or its hexagon looks squeezed.
		local long = (item.Attachment1.CFrame.Position - item.Attachment0.CFrame.Position).Magnitude
		assert(math.abs(long - item.Width0) < 0.1 and item.Width0 == item.Width1, "A tile isn't as long as it is wide")
	end
end
assert(whole > 50 and broken > 50, `{whole} hexagons and {broken} shards fly`)
pass(2)
assert(not next(world) and #runs == 0, "A broken shield leaves something behind")
assert(played.ShieldArc >= 8, "No current runs over the mech")

-- Phones and mechs far away get less than half as many tiles.
isLight = true
Honeycombs.shatter(mech, newBubble(), nil)
pass(0.3)
assert(count("Beam") > 0 and count("Beam") < #tiles / 2, `{count("Beam")} tiles show on a phone`)
pass(2)
isLight = false

-- However many shields break at once, all mechs together never show more than 600 tiles, or 200 on phones, and every
-- bubble goes.
for _, input in { "Mouse", "Touch" } do
	services.UserInputService.PreferredInput = input
	played = {}
	for _ = 1, 32 do
		Honeycombs.shatter(mech, newBubble(), nil)
	end
	pass(0.3)
	local most = if input == "Touch" then 200 else 600
	assert(count("Beam") > most / 3 and count("Beam") <= most, `{count("Beam")} tiles at once with {input}`)
	assert(played.ShieldBreak == 32, "A shield breaks without a flash")
	pass(2)
end
services.UserInputService.PreferredInput = "Mouse"
assert(not next(world) and #runs == 0)
isSeen = false
Honeycombs.shatter(mech, newBubble(), nil)
assert(not next(world), "A bubble too far away to see stays")
isSeen = true

-- For players who asked for less motion, nothing flies.
gui.ReducedMotionEnabled = true
local still = newBubble()
Honeycombs.shatter(mech, still, nil)
pass(0.6)
for item in world do
	if item.ClassName == "Beam" then
		local middle = item.Attachment0.CFrame.Position:Lerp(item.Attachment1.CFrame.Position, 0.5)
		assert(math.abs(middle.Magnitude - 100) < 0.5, "A tile flies for a player who asked for less motion")
	end
end
pass(2)
gui.ReducedMotionEnabled = false

-- Hits: the tiles light up, stay on under fire without piling up, go out by themselves, and leave with their bubble.
bubble = newBubble()
Honeycombs.touch(bubble, Vector3.xAxis, 0.13)
pass(0.1)
local small = count("Beam")
assert(small > 0 and small < 20, `{small} tiles light up around a small shot`)
for _ = 1, 100 do
	Honeycombs.touch(bubble, Vector3.xAxis, 0.13)
	pass(1 / 60)
	assert(count("Beam") == small, "Steady fire piles up tiles")
end
local isBright = false
for item in world do
	isBright = isBright or (item.ClassName == "Beam" and item.Transparency[1] < 0.5)
end
assert(isBright, "The tiles go dark under steady fire")
-- The camera goes away under steady fire. Tiles of the finer honeycomb would stay lit in the wrong places.
isLight = true
Honeycombs.touch(bubble, Vector3.xAxis, 0.13)
assert(count("Beam") > 0 and count("Beam") < small, "The fine tiles stay next to the coarse ones")
isLight = false
pass(1)
assert(count("Beam") == 0 and count("Attachment") == 0 and #runs == 0, "The tiles around a hit stay")
Honeycombs.touch(bubble, Vector3.xAxis, 0.23)
bubble:Destroy()
pass(0.1)
assert(not next(world) and #runs == 0, "The tiles outlive their bubble")
local far = {}
for i = 1, 64 do
	far[i] = newBubble()
	Honeycombs.touch(far[i], anyWay(), 0.23)
end
pass(0.05)
assert(count("Beam") <= 600, `Hits light up {count("Beam")} tiles at once`)
-- A bubble close to the camera gets its tiles all the same. The ones far away go without.
local close = newBubble()
close.Position = Vector3.new(0, 0, 390)
Honeycombs.touch(close, Vector3.xAxis, 0.23)
pass(0.05)
local own = 0
for item in world do
	own += if item.ClassName == "Beam" and item.Parent == close then 1 else 0
end
assert(own > 20 and count("Beam") <= 600, `The bubble next to the camera has {own} lit tiles`)
Honeycombs.shatter(mech, close, nil)
pass(0.15)
own = 0
for item in world do
	own += if item.ClassName == "Beam" and item.Parent == close then 1 else 0
end
assert(own >= #tiles - 60 and count("Beam") <= 600, `The one that breaks next to the camera has {own} tiles`)
pass(3)
assert(count("Beam") == 0 and count("Attachment") == 0 and #runs == 0, "Tiles stay after a big fight")

print("ok: a honeycomb without holes, tiles that light up around a hit, and a bubble that shatters and is gone")

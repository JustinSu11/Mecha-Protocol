-- The honeycomb of a shield's bubble: a ripple runs over it from where a shot goes in, and all of it shatters when the
-- shield breaks. Justin asked for that on 2026-12-25: "B with hexagonal pattern loke shields in frieren", "Yes, on hits
-- too", and then "it should be more faint and the hexagons should only be visible as the wave from hits passes over it".
-- The numbers are those of docs/DESIGN.md. The client's own code runs here on stand-ins for Roblox.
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
		return (from or 0) + ((to or 1) - (from or 0)) * math.random()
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

local tiles = Honeycomb.tiles(Honeycomb.FINE)
-- A ball can't close with hexagons alone: exactly twelve tiles have five neighbors (Euler's formula).
local fives, area = 0, 0
for i, tile in tiles do
	assert(#tile.beside == 5 or #tile.beside == 6, `A tile has {#tile.beside} neighbors`)
	fives += if #tile.beside == 5 then 1 else 0
	for _, other in tile.beside do
		assert(table.find(tiles[other].beside, i), "A tile isn't the neighbor of its neighbor")
		assert((tiles[other].way - tile.way).Magnitude < tile.size * 2.2, "Two neighbors are far apart")
	end
	area += 1.5 * math.sqrt(3) * tile.size ^ 2
	assert(math.abs(tile.way.Magnitude - 1) < 1e-4 and math.abs(tile.up:Dot(tile.way)) < 1e-4, "A tile is crooked")
	assert(tile.tint >= 0 and tile.tint <= 1)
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
-- A tile lies flat on the bubble, and its corners point between its neighbors, so their sides meet.
local crooked = 0
for _, tile in tiles do
	local lies = Honeycomb.lies(tile)
	assert(lies.Position:FuzzyEq(tile.way, 1e-4) and lies.LookVector:Dot(tile.way) < -0.999, "A tile isn't flat")
	local toNext = (tiles[tile.beside[1]].way - tile.way).Unit
	local degrees = math.deg(math.acos(math.clamp(lies.UpVector:Dot(toNext), -1, 1)))
	crooked += if math.min(math.abs(degrees - 30), math.abs(degrees - 90), math.abs(degrees - 150)) < 12 then 0 else 1
end
assert(crooked <= 12, `{crooked} tiles are turned the wrong way`)

-- What the pieces do. The sound of a breaking shield is loudest 0.2 seconds after the hit, so that is when it bursts.
assert(Honeycomb.BURSTS == 0.2)
local down, east = -Vector3.yAxis, Vector3.xAxis
local pieces = Honeycomb.pieces(tiles, east, random, 480, down)
local count, slabs, groups, singles, seen = 0, 0, 0, 0, {}
for _, piece in pieces do
	local size = #piece.tiles
	count += size
	assert(size <= 9, `{size} tiles stay together`)
	slabs += if size >= 5 then 1 else 0
	groups += if size > 1 and size < 5 then 1 else 0
	singles += if size == 1 then 1 else 0
	assert(piece.free >= 0.2 and piece.free <= 0.35, "A piece comes loose too early or too late")
	assert(piece.free + piece.lasts <= 2, "A piece is still there two seconds later")
	assert(
		Honeycomb.moved(piece, piece.free, down):FuzzyEq(CFrame.new(), 1e-3),
		"A piece leaves the bubble before it bursts"
	)
	local early = Honeycomb.moved(piece, piece.free + 0.1, down) * piece.middle
	assert(early.Magnitude > 1, "A piece flies through the mech")
	for _, tile in piece.tiles do
		assert(not seen[tile], "A tile flies twice")
		seen[tile] = true
		assert(Honeycomb.shine(piece, tile, east, 0.2) > 0.4, "A tile isn't lit yet when the bubble bursts")
		-- It never just pops off.
		local before = Honeycomb.shine(piece, tile, east, piece.free)
		for age = piece.free, piece.free + piece.lasts, 1 / 60 do
			local shows, hot, big = Honeycomb.shine(piece, tile, east, age)
			assert(shows <= 0.5, "A piece is more than half solid, and Justin wants them faint")
			assert(shows <= before + 1e-6 and before - shows < 0.13, "A tile disappears at once")
			assert(hot >= 0 and hot <= 1 and big > 0 and big <= 1)
			before = shows
		end
	end
end
assert(count == 480, `A bubble breaks into {count} tiles`)
assert(slabs > 10 and groups > 20 and singles > 40, `{slabs} slabs, {groups} groups and {singles} single tiles`)
-- How fast a piece flies is partly chance, so one bubble alone can turn out even.
local nearSpeed, nearCount, farSpeed, farCount = 0, 0, 0, 0
for _ = 1, 20 do
	for _, piece in Honeycomb.pieces(tiles, east, random, 480, down) do
		local speed = (Honeycomb.moved(piece, piece.free + 0.1, down) * piece.middle - piece.middle).Magnitude
		if piece.flies and piece.middle.X > 0.5 then
			nearSpeed += speed
			nearCount += 1
		elseif piece.flies and piece.middle.X < -0.5 then
			farSpeed += speed
			farCount += 1
		end
	end
end
assert(nearSpeed / nearCount > farSpeed / farCount * 1.3, "The side that was hit doesn't fly faster")
local few = 0
for _, piece in Honeycomb.pieces(tiles, east, random, 100, down) do
	few += #piece.tiles
end
assert(few == 100, `{few} tiles of 100 fly`)
assert(#Honeycomb.pieces(tiles, east, random, 0, down) == 0)
-- In Studio, a bubble that couldn't have all of its tiles looked broken before it burst (2026-12-25), above all the second
-- of two that broke together. So the tiles that a player sees best are the last ones to be left out.
local behind = (down - roblox.Vector3.zAxis).Unit
local shownTiles, shownCount = {}, 0
for _, piece in Honeycomb.pieces(tiles, east, random, 400, behind) do
	for _, tile in piece.tiles do
		shownTiles[tile] = true
		shownCount += 1
	end
end
assert(shownCount == 400, `A bubble breaks into {shownCount} tiles`)
local missing = 0
for _, tile in tiles do
	missing += if tile.way.Z > 0 and tile.way.Y > -0.5 and not shownTiles[tile] then 1 else 0
end
assert(missing == 0, `The side in sight misses {missing} tiles`)
-- The second one gets 200, and shows them in one piece, without a hole, right where the camera looks.
local second = {}
for _, piece in Honeycomb.pieces(tiles, east, random, 200, behind) do
	for _, tile in piece.tiles do
		second[tile] = true
	end
end
for _, tile in tiles do
	assert(second[tile] or tile.way:Dot(-behind) < 0.45, "The second of two shields has a hole")
end
-- The light runs from the hit to the other side.
local first, last = tiles[1], tiles[1]
for _, tile in tiles do
	first = if tile.way.X > first.way.X then tile else first
	last = if tile.way.X < last.way.X then tile else last
end
assert(Honeycomb.shine(pieces[1], first, east, 0.05) > 0.15, "The light doesn't start at the hit")
assert(Honeycomb.shine(pieces[1], last, east, 0.05) == 0, "The light is everywhere at once")

-- A ripple runs outward from the hit and goes out.
local function lit(reach: number, age: number): number
	local shows, found = {}, 0
	Honeycomb.glow(Honeycomb.wave(tiles, east, reach), age, shows, {})
	for _, share in shows do
		assert(share > 0 and share <= 0.5, "A tile is more than half solid, and Justin wants them faint")
		found += if share > 0.1 then 1 else 0
	end
	return found
end
assert(lit(0.5, 0.02) < lit(0.5, 0.1) and lit(0.5, 0.1) < lit(0.5, 0.25), "The ripple doesn't spread")
assert(lit(0.5, 1) == 0 and lit(0.16, 1) == 0, "A ripple lasts longer than a second")
assert(lit(0.16, 0.15) >= 7 and lit(0.16, 0.15) < lit(0.5, 0.15), "A small shot ripples as much as a big one")
for age = 0, 1, 0.05 do
	assert(lit(0.5, age) < #tiles / 3, "A ripple lights up most of the bubble at once")
end
-- "The hexagons should only be visible as the wave from hits passes over it": each tile is dark, shows while the ripple
-- passes, and is dark again right after, while the ripple goes on.
local ripple = Honeycomb.wave(tiles, tiles[1].way, 0.5)
local first, last = {}, {}
for frame = 0, 60 do
	local shows = {}
	Honeycomb.glow(ripple, frame / 60, shows, {})
	for i, share in shows do
		if share > 0.08 then
			first[i], last[i] = first[i] or frame / 60, frame / 60
		end
	end
end
local function away(i: number): number
	return math.deg(math.acos(math.clamp(tiles[i].way:Dot(tiles[1].way), -1, 1)))
end
local passed = 0
for i, start in first do
	passed += 1
	assert(last[i] - start < 0.45, `A tile shows for {last[i] - start} seconds`)
	assert(away(i) < 90, "A hit lights up the other side of the bubble")
	for other, later in first do
		assert(away(other) < away(i) + 12 or later >= start, "A tile lights up before one that is closer to the hit")
	end
end
assert(
	passed > 150 and last[1] < 0.3,
	`The ripple passes {passed} tiles, and the first one goes dark after {last[1]} s`
)
local shows, hot = {}, {}
Honeycomb.glow(ripple, 0.05, shows, hot)
-- A second hit never makes a tile darker.
local before = table.clone(shows)
Honeycomb.glow(Honeycomb.wave(tiles, east, 0.5), 0.3, shows, hot)
for i, share in before do
	assert(shows[i] >= share, "A second hit makes a tile darker")
end

-- The client's side of it.
local now = 0
local world: { [any]: true } = {}
local runs: { () -> () } = {}
local function new(class: string): any
	local made: any = { ClassName = class }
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
	function made:FindFirstChild(wanted)
		for item in world do
			if item.Parent == self and item.Name == wanted then
				return item
			end
		end
		return nil
	end
	function made:IsA()
		return true
	end
	function made:Emit(number)
		self.count = number
	end
	return made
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
local isLight, isSeen, hasMesh, played = false, true, false, {}
local gui = { ReducedMotionEnabled = false }
local services: { [string]: any } = {
	UserInputService = { PreferredInput = "Mouse" },
	GuiService = gui,
	ReplicatedStorage = folder({
		Shared = folder({
			FxImages = { Ember = "Ember", Needle = "Needle" },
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
local asked = Vector3.zero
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
					seen = function(at)
						asked = at
						return isSeen, isLight
					end,
					play = function(name)
						assert(Vfx.effects[name], `There is no effect {name}`)
						played[name] = (played[name] or 0) + 1
					end,
					facing = function() end,
					floor = function() end,
				},
				EffectMeshes = {
					copy = function(name)
						if not hasMesh then
							return nil
						end
						local tile = new("MeshPart")
						tile.Name = name
						tile.Size = Vector3.new(1.73, 2, 0.1)
						return tile
					end,
				},
				PlayerSettings = {
					flash = function(strength)
						return Settings.flash(strength, false)
					end,
				},
			}),
		},
		workspace = {
			CurrentCamera = camera,
			BulkMoveTo = function(_, parts, places)
				assert(#parts == #places)
				for i, part in parts do
					part.CFrame = places[i]
				end
			end,
		},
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
-- The tiles that show. The others wait to be used again.
local function shown(): { any }
	local found = {}
	for item in world do
		if item.ClassName == "MeshPart" and item.Name == "ShieldTile" and item.Transparency < 1 then
			table.insert(found, item)
		end
	end
	return found
end
local function left(): number
	local found = 0
	for item in world do
		found += if item.Name == "ShieldTile" then 0 else 1
	end
	return found
end
-- Returns the most tiles that showed at once.
local function pass(seconds: number): number
	local most = 0
	for _ = 1, math.round(seconds * 60) do
		now += 1 / 60
		for _, run in table.clone(runs) do
			run()
		end
		most = math.max(most, #shown())
	end
	return most
end
local function newBubble(): any
	local bubble = new("MeshPart")
	bubble.Name, bubble.Parent = "ShieldBubble", "workspace"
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

-- Until the mesh of the tiles has loaded, a shield still breaks with a flash.
local plain = newBubble()
Honeycombs.touch(plain, Vector3.xAxis, 0.3)
Honeycombs.shatter(mech, plain, nil)
assert(pass(3) == 0 and played.ShieldBreak == 1)
assert(left() == 0 and #runs == 0)
hasMesh, played = true, {}

-- The bubble moves along with its mech until it bursts. An anchored bubble that is still joined to the mech would hold the
-- mech in place.
local bubble = newBubble()
Honeycombs.shatter(mech, bubble, Vector3.xAxis)
pass(0.18)
assert(not bubble.Anchored and bubble:FindFirstChildOfClass("WeldConstraint"), "It bursts too early")
assert(not played.ShieldBreak)
bubble.CFrame += Vector3.new(30, 0, 0)
pass(1 / 60)
for _, tile in shown() do
	local away = (tile.CFrame.Position - bubble.CFrame.Position).Magnitude
	assert(math.abs(away - 100) < 2, "The tiles stay behind while the mech walks on")
end
pass(0.05)
assert(bubble.Anchored and not bubble:FindFirstChildOfClass("WeldConstraint"), "The bubble holds its mech")
assert(played.ShieldBreak == 1 and bubble:FindFirstChildOfClass("ParticleEmitter"), "It bursts without a flash")
assert(#shown() > 350 and #shown() <= 400, `It bursts into {#shown()} tiles`)
pass(1.9)
assert(#shown() == 0 and left() == 0 and #runs == 0, "A broken shield leaves something behind")
assert(played.ShieldArc >= 4, "No current runs over the mech")

-- Phones and mechs far away get less.
isLight = true
Honeycombs.shatter(mech, newBubble(), nil)
local most = pass(0.4)
assert(most > 80 and most <= 100, `{most} tiles show on a phone`)
pass(2)
isLight = false
-- The bubble of a huge mech fills the screen from far away, so what counts is how far its closest side is.
local huge = newBubble()
Honeycombs.touch(huge, Vector3.xAxis, 0.3)
local whole = (camera.CFrame.Position - huge.Position).Magnitude
local counted = (camera.CFrame.Position - asked).Magnitude
assert(math.abs(counted - (whole - 100)) < 1, `A bubble with a radius of 100 studs, {whole} away, counts as {counted}`)
pass(2)
huge:Destroy()

-- However many shields break at once, all mechs together never show more than 600 tiles, or 200 on phones, and every
-- bubble goes. The tiles are used again.
for _, input in { "Mouse", "Touch" } do
	services.UserInputService.PreferredInput = input
	played = {}
	for _ = 1, 32 do
		Honeycombs.shatter(mech, newBubble(), nil)
	end
	local limit = if input == "Touch" then 200 else 600
	most = pass(0.4)
	assert(most > limit * 0.8 and most <= limit, `{most} tiles at once with {input}`)
	assert(played.ShieldBreak == 32, "A shield breaks without a flash")
	pass(2)
	assert(#shown() == 0 and left() == 0 and #runs == 0)
end
services.UserInputService.PreferredInput = "Mouse"
isSeen = false
Honeycombs.shatter(mech, newBubble(), nil)
Honeycombs.touch(newBubble(), Vector3.xAxis, 0.3)
assert(#runs == 0, "A bubble too far away to see is drawn")
for item in table.clone(world) do
	if item.Name == "ShieldBubble" then
		item:Destroy()
	end
end
isSeen = true

-- For players who asked for less motion, nothing flies.
gui.ReducedMotionEnabled = true
local still = newBubble()
Honeycombs.shatter(mech, still, nil)
pass(0.6)
for _, tile in shown() do
	local away = (tile.CFrame.Position - still.CFrame.Position).Magnitude
	assert(math.abs(away - 100) < 2, "A tile flies for a player who asked for less motion")
end
pass(2)
gui.ReducedMotionEnabled = false

-- Hits: the ripples of steady fire run on without piling up, go out by themselves, and leave with their bubble.
bubble = newBubble()
Honeycombs.touch(bubble, Vector3.xAxis, 0.16)
local small = pass(0.65)
assert(small > 6 and small < 60, `{small} tiles light up around a small shot`)
pass(0.1)
assert(#shown() == 0 and #runs == 0, "The tiles around a hit stay")
local dimmest = 0
for shot = 1, 100 do
	Honeycombs.touch(bubble, Vector3.xAxis, 0.16)
	assert(pass(1 / 15) < 100, "Steady fire piles up tiles")
	local clearest = 1
	for _, tile in shown() do
		clearest = math.min(clearest, tile.Transparency)
	end
	dimmest = if shot > 2 then math.max(dimmest, clearest) else 0
end
assert(dimmest < 0.8, "The shield goes dark under steady fire")
local quiet = #shown()
Honeycombs.touch(bubble, -Vector3.xAxis, 0.5)
pass(0.2)
assert(#shown() > quiet + 20, "A cannon doesn't show on a bubble that is under small fire")
bubble:Destroy()
pass(0.1)
assert(#shown() == 0 and left() == 0 and #runs == 0, "The tiles outlive their bubble")

-- In a big fight, the bubbles close to the camera get their tiles, and the ones far away go without.
local close = newBubble()
close.Position = Vector3.new(0, 0, 390)
local others = {}
for i = 1, 64 do
	others[i] = newBubble()
	Honeycombs.touch(others[i], anyWay(), 0.5)
end
assert(pass(0.1) <= 600)
Honeycombs.touch(close, Vector3.xAxis, 0.5)
most = pass(0.15)
assert(most > 500 and most <= 600, `Hits light up {most} tiles at once`)
local own = 0
for _, tile in shown() do
	own += if (tile.CFrame.Position - close.CFrame.Position):Dot(close.CFrame.RightVector) > 0 then 1 else 0
end
assert(own > 60, `The bubble next to the camera has {own} lit tiles`)
-- One that breaks takes its tiles from the hits.
Honeycombs.shatter(mech, close, Vector3.xAxis)
assert(pass(0.4) <= 600, "A breaking shield doesn't count what hits light up")
pass(3)
for _, other in others do
	other:Destroy()
end
assert(#shown() == 0 and left() == 0 and #runs == 0, "Tiles stay after a big fight")

print("ok: a honeycomb without holes, a wave of tiles around a hit, and a bubble that glows, shatters and is gone")

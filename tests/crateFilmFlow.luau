--!strict
-- Justin asked on 2026-12-25 for a film without a single visible cut. So where one part of it ends and the next one starts,
-- the camera, the crate and the light have to go on as they were.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local CFrame, Vector3, Color3 = roblox.CFrame, roblox.Vector3, roblox.Color3
local stubs: { [string]: any } = {}
local function open(path: string): any
	local folder = {
		WaitForChild = function(_, name: string): string
			return name
		end,
	}
	return luau.load(fs.readFile(path), {
		environment = setmetatable({
			CFrame = CFrame,
			Vector3 = Vector3,
			Color3 = Color3,
			script = { Parent = folder },
			game = {
				GetService = function()
					return {
						WaitForChild = function()
							return folder
						end,
						ExposureCompensation = 0,
					}
				end,
			},
			Enum = { NormalId = {}, ZIndexBehavior = {}, Material = {} },
			Instance = {
				new = function(): any
					return {}
				end,
			},
			UDim2 = roblox.UDim2,
			Vector2 = roblox.Vector2,
			require = function(name: string): any
				return stubs[name]
			end,
		}, { __index = getfenv() }),
	})()
end
local FilmTracks = open("src/shared/FilmTracks.luau")
local KingpinShots = open("src/client/KingpinShots.luau")
stubs.FilmKit = {
	clamp = function(x: number): number
		return math.clamp(x, 0, 1)
	end,
	mix = function(a: number, b: number, x: number): number
		return a + (b - a) * x
	end,
	ease = function(x: number): number
		x = math.clamp(x, 0, 1)
		return x * x * (3 - 2 * x)
	end,
}
local KingpinLooks = open("src/client/KingpinLooks.luau")
local KingpinLamps = open("src/client/KingpinLamps.luau")

local DATA = "src/shared/KingpinFilm/"
local heads = serde.decode("json", fs.readFile(DATA .. "Heads.txt"))
local packed = fs.readFile(DATA .. "Tracks1.txt") .. fs.readFile(DATA .. "Tracks2.txt")
local letters: { [number]: number } = {}
for i, letter in { string.byte("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/", 1, -1) } do
	letters[letter] = i - 1
end
local bytes = buffer.create(#packed // 4 * 3)
for i = 0, #packed // 4 - 1 do
	local a, b, c, d = string.byte(packed, i * 4 + 1, i * 4 + 4)
	local all = letters[a] * 262144 + letters[b] * 4096 + (letters[c] or 0) * 64 + (letters[d] or 0)
	buffer.writeu8(bytes, i * 3, all // 65536)
	buffer.writeu8(bytes, i * 3 + 1, all // 256 % 256)
	buffer.writeu8(bytes, i * 3 + 2, all % 256)
end
local _, padding = string.gsub(packed, "=", "")
local whole = string.sub(buffer.tostring(bytes), 1, #packed // 4 * 3 - padding)
local shots = FilmTracks.openAll(buffer.fromstring(serde.decompress("zstd", whole)), heads)

type View = { place: any, tan: number }
local function view(shot: any, x: number): View
	local cam = shot.track.cam
	local place = FilmTracks.pose(FilmTracks.vec(cam, x, 0), FilmTracks.turn(cam, x, 3))
	return { place = place, tan = math.tan(math.rad(FilmTracks.at(cam, x, 7)) / 2) }
end
local function between(a: any, b: any): number
	return math.deg(math.acos(math.clamp(a.LookVector:Dot(b.LookVector), -1, 1)))
end
-- Where the crate stands in the picture, in heights of the screen, and how large it is there.
local function crate(shot: any, x: number, seen: View): (number, number, number)
	local track = shot.track.crate
	local at = seen.place:PointToObjectSpace(FilmTracks.vec(track, x, 0))
	return at.X / -at.Z / (2 * seen.tan), at.Y / -at.Z / (2 * seen.tan), FilmTracks.at(track, x, 7) / (-at.Z * seen.tan)
end

for i, one in KingpinShots.SHOTS do
	local shot = shots[one.name]
	local last = shot.track.cam.moments - 1
	-- Inside a part the camera turns by at most 5 degrees from one sixtieth of a second to the next, which is a fast swing.
	for x = 1, last do
		local turned = between(view(shot, x - 1).place, view(shot, x).place)
		assert(turned < 5, `{one.name} turns by {turned} degrees at once, {x / shot.rate} s after it starts`)
	end
	local after = KingpinShots.SHOTS[i + 1]
	if not after then
		assert(math.abs(one.at + one.long - KingpinShots.LASTS) < 1e-6, "the film ends too early or too late")
		continue
	end
	assert(math.abs(one.at + one.long - after.at) < 1e-6, `there is a hole between {one.name} and {after.name}`)
	local other = shots[after.name]
	-- A track may go on after its shot ends.
	last = math.round(one.long * shot.rate)
	local from, to = view(shot, last), view(other, 0)
	if one.place == after.place then
		local moved = (from.place.Position - to.place.Position).Magnitude
		assert(moved < 1, `the camera jumps {moved} studs between {one.name} and {after.name}`)
		assert(between(from.place, to.place) < 1, `the camera jumps to another way between {one.name} and {after.name}`)
		assert(math.abs(from.tan - to.tan) < 0.01, `the picture jumps nearer between {one.name} and {after.name}`)
	end
	if shot.track.crate and other.track.crate then
		local x, y, size = crate(shot, last, from)
		local newX, newY, newSize = crate(other, 0, to)
		local moved = math.max(math.abs(newX - x), math.abs(newY - y))
		assert(moved < 0.02, `the crate jumps {moved} of the screen between {one.name} and {after.name}`)
		assert(math.abs(math.log(newSize / size)) < 0.05, `the crate jumps to another size after {one.name}`)
	end
end

-- The stars. The camera falls through one sky and comes down into the yard under another, and they are the same stars.
do
	local fall, punch = shots.fall, shots.punch
	local function toStars(shot: any, x: number, seconds: number): any
		return KingpinShots.skyTurned(seconds):Inverse() * view(shot, x).place.Rotation
	end
	local before = toStars(fall, (punch.a - fall.a) * fall.rate, punch.a - 1e-4)
	local after = toStars(punch, 0, punch.a + 1e-4)
	assert(between(before, after) < 0.5, `the stars jump {between(before, after)} degrees when the yard comes`)
	local rolled = math.deg(math.acos(math.clamp(before.UpVector:Dot(after.UpVector), -1, 1)))
	assert(rolled < 0.5, `the stars roll {rolled} degrees at once when the yard comes`)
	-- In Studio on 2026-12-26 a board of lamps was in the picture's corner from one frame to the next, when the yard came. It has to
	-- slide in. It stands on the mast half a bay beside the gate, 206 studs wide and from about 610 to 711 studs high.
	local eye, half = view(punch, 0), math.rad(360 / 32 / 2)
	for _, side in { -103, 103 } do
		for _, high in { 610, 711 } do
			local corner = CFrame.Angles(0, half, 0) * Vector3.new(side, high, 3202 - 18) - Vector3.new(0, 0, 2642)
			local seen = eye.place:PointToObjectSpace(corner - Vector3.new(0, KingpinShots.LIFT, 0))
			local x, y = seen.X / -seen.Z / eye.tan / (16 / 9), seen.Y / -seen.Z / eye.tan
			assert(math.max(math.abs(x), math.abs(y)) > 0.95, `the yard comes with a lamp in the picture, at {x}, {y}`)
		end
	end
end

-- The light. The black hole hides the way to the gun and back, and the day has a light of its own.
local function light(seconds: number): { number }
	local one, other, share = KingpinShots.light(seconds)
	local from, to = KingpinLooks.LOOKS[one.name], KingpinLooks.LOOKS[other.name]
	local function mixed(name: string): number
		return from[name] + (to[name] - from[name]) * share
	end
	local all = { mixed("sun"), mixed("specular"), mixed("exposure"), mixed("yard") }
	for i, look in { from, to } do
		local part = if i == 1 then 1 - share else share
		for _, lamp in look.lamps do
			local follows = lamp.follows
			local strength = if follows == "fire" then 1 else KingpinLamps.strength(follows, seconds)
			all[5] = (all[5] or 0) + lamp.brightness * strength * part
		end
	end
	return all
end
for _, join in { 5.1, 6.45, 7.9, 9.65, 12.75, 14.05, 19.85, 21.15 } do
	local before, after = light(join - 1e-4), light(join + 1e-4)
	for i, value in before do
		assert(
			math.abs(value - after[i]) < 0.05 * math.max(1, value),
			`the light jumps at {join} s from {value} to {after[i]}`
		)
	end
end

-- The lamps on the crate and the letters. In Studio on 2026-12-26 the stones' red light was there from one picture to the next, and the
-- letters flickered. No lamp gets brighter by more than an eighth of its full light in a sixtieth of a second, and a letter that is lit
-- stays lit. All of them are before the gun fires, at 24.05 s.
do
	local function check(
		name: string,
		from: number,
		to: number,
		strength: (seconds: number) -> number,
		isLasting: boolean
	)
		local most, before, values = 0, strength(from), {}
		for i = math.ceil(from * 60), math.floor(to * 60) do
			values[#values + 1] = strength(i / 60)
			most = math.max(most, values[#values])
		end
		for i, value in values do
			assert(value - before <= most / 8, `{name} jumps from {before} to {value} at {from + i / 60} s`)
			assert(not isLasting or value >= before, `{name} gets darker at {from + i / 60} s`)
			before = value
		end
		assert(not isLasting or before == 1, `{name} isn't lit at {to} s`)
	end
	check("the stones' light", 9.65, 12.2, function(seconds)
		return KingpinLamps.strength("gems", seconds)
	end, false)
	for i = 1, #"CALAMITY" do
		check(`letter {i}`, KingpinShots.LETTERS, 24.05, function(seconds)
			return KingpinLamps.letter(i, seconds - KingpinShots.LETTERS)
		end, true)
	end
end

-- The stage in the middle of the yard stood right before the camera in Studio on 2026-12-25, where it flies out of the hole.
-- It is 70 studs high and made of four pieces, 124 studs to the sides of the middle and up to 175 studs wide each way. The
-- crate lands 2,642 studs from there. So wherever the camera comes near it that low, all four have to be hidden.
local isHidden = true
for _, x in { -124, 124 } do
	for _, z in { -124, 124 } do
		local at = Vector3.new(x, 35, z - 2642 + KingpinShots.OUT)
		local isInside = false
		for _, box in KingpinShots.CLEAR do
			local isAcross = at.X > box.low.X and at.X < box.high.X
			isInside = isInside or box.place == "out" and isAcross and at.Z > box.low.Z and at.Z < box.high.Z
		end
		isHidden = isHidden and isInside
	end
end
for _, one in KingpinShots.SHOTS do
	local shot = shots[one.name]
	for x = 0, if one.place == "out" then shot.track.cam.moments - 1 else -1 do
		local eye = view(shot, x).place.Position
		local isNear = math.abs(eye.X) < 400 and math.abs(eye.Z + 2642 - KingpinShots.OUT) < 400
		assert(isHidden or eye.Y > 160 or not isNear, `the stage of the yard stands before the camera at {eye}`)
	end
end

-- The approved film's gun is black until 19.4 seconds. Then light runs over it, and at 19.9 all of it is lit.
local pieces = serde.decode("json", fs.readFile(DATA .. "Pieces.txt"))
for _, piece in pieces.gun do
	local at = 17.45 + piece.lit
	assert(at > 19.45 and at < 19.85, `{piece.m[1]} lights up at {at} s`)
end
-- In the film sparks fly where a piece snaps into the gun: 41 times between 17.9 and 19.3 seconds, all within the picture. The
-- first is on the right of the hole and the third on its left, measured in the film's pictures at 18.02 and 18.22 seconds.
assert(#pieces.sparks == 41, `{#pieces.sparks} pieces spark`)
for i, spark in pieces.sparks do
	assert(spark[1] > 0.45 and spark[1] < 1.85, `piece {i} sparks at {17.45 + spark[1]} s`)
	local seen = view(shots.build, (spark[1] + 0.05) * shots.build.rate)
	local at = seen.place:PointToObjectSpace(Vector3.new(spark[3], spark[4], spark[5]) + seen.place.Position.Unit * 3)
	local wide, high = at.X / -at.Z / (2 * seen.tan), at.Y / -at.Z / (2 * seen.tan)
	assert(math.abs(wide) < 0.889 and math.abs(high) < 0.5, `piece {i} sparks beside the picture`)
	local measured = ({ [1] = { 1100, 530 }, [3] = { 696, 555 } })[i]
	if measured then
		local off = math.max(math.abs(960 + wide * 1080 - measured[1]), math.abs(540 - high * 1080 - measured[2]))
		assert(off < 12, `piece {i} sparks {off} pixels off`)
	end
end

-- The third recording in Studio, on 2026-12-25: the film's sky hung before the back walls of the bays, so its red sunset showed
-- inside three gates. docs/maps/giant-bay.md: the gates stand 3,202 studs from the middle of the yard, one every 11.25 degrees.
-- The back walls stand 1,278 studs behind them. The crate stands 560 studs before the gates.
do
	local GATES, BACK, STEP, BEFORE = 3202, 1278, 11.25, 560
	local farthest = 0
	for _, one in KingpinShots.SHOTS do
		if one.place ~= "yard" and one.place ~= "out" then
			continue
		end
		local shot = shots[one.name]
		local middle = Vector3.new(0, 0, BEFORE - GATES + (if one.place == "out" then KingpinShots.OUT else 0))
		for x = 0, shot.track.cam.moments - 1 do
			local seen = view(shot, x)
			for bay = 0, 31 do
				for side = -186, 186, 186 do
					local turned = CFrame.Angles(0, math.rad(bay * STEP), 0)
					local wall = middle + turned * Vector3.new(side, 100, GATES + BACK)
					local at = seen.place:PointToObjectSpace(wall)
					local wide = seen.tan * 16 / 9
					if at.Z < 0 and math.abs(at.X / at.Z) < wide and math.abs(at.Y / at.Z) < seen.tan then
						farthest = math.max(farthest, at.Magnitude)
					end
				end
			end
		end
	end
	assert(farthest > 3000, "the camera never sees into the bays")
	assert(KingpinShots.SKY > farthest, `the sky hangs before a wall {farthest} studs away`)
end

-- The stones that rise with the black hole fly out of the strike and lie in the yard until then. Two dozen of them stood there from
-- one picture to the next on 2026-12-25, which looked like a cut. The ground is built here with stand-ins for its pieces.
do
	local function piece(size: any): any
		return {
			Size = size,
			IsA = function()
				return true
			end,
		}
	end
	local made: { any } = {}
	local kit = stubs.FilmKit
	kit.vector = function(value: any): any
		return Vector3.new(value[1], value[2], value[3])
	end
	kit.name = function(value: any): any
		return value
	end
	kit.group = function(): any
		return {
			GetChildren = function()
				return made
			end,
		}
	end
	kit.piece = function(_, name: string, _, color: any): any
		local part = piece(Vector3.new(1, 1, 1))
		part.name, part.color = name, color:ToHex()
		table.insert(made, part)
		return part
	end
	kit.part = function(): any
		return piece(Vector3.new(1, 1, 1))
	end
	kit.face, kit.image, kit.dot = function(): any
		return {}
	end, function(): any
		return {}
	end, function() end
	stubs.FilmTracks, stubs.KingpinShots = FilmTracks, KingpinShots
	local flat = { "piece", { 0, 0, 0 }, { 1, 1, 1 } }
	local slabs, rocks: { any } = {}, {}
	for i = 1, shots.s_land.track.slabsp.columns // 3 do
		slabs[i] = { top = flat, side = flat }
	end
	for i = 1, 3 do
		rocks[i] = flat
	end
	local where: { [any]: any } = {}
	local away = CFrame.new(0, -5000, 0)
	local ground = open("src/client/KingpinGround.luau").new({
		kit = {
			frame = CFrame.new(),
			groundColor = Color3.new(1, 1, 1),
			picture = function() end,
			pieces = { slabs = slabs, rim = {}, rocks = rocks, loose = { flat } },
		},
	}, function(part: any, place: any)
		where[part] = place
	end, away, shots)
	local risers: { any } = {}
	for _, part in made do
		if part.color == "4a4648" then
			table.insert(risers, part)
		end
	end
	assert(#risers == 130, `{#risers} stones rise`)
	-- How far the fastest one moves in a sixtieth of a second, in studs: they are thrown up to 92 studs far in half a second.
	local FASTEST = 8
	local before: { [any]: any } = {}
	for i = 0, math.floor((14.3 - KingpinShots.HIT) * 60) do
		local seconds = KingpinShots.HIT + 0.02 + i / 60
		local shot = KingpinShots.SHOTS[1]
		for _, one in KingpinShots.SHOTS do
			shot = if seconds >= one.at then one else shot
		end
		ground.draw(shot, seconds, CFrame.new())
		for _, part in risers do
			local place = where[part].Position
			assert(place.Y > -50, `a stone is missing at {seconds} s`)
			local moved = if before[part] then (place - before[part]).Magnitude else 0
			assert(moved < FASTEST, `a stone jumps {moved} studs at {seconds} s`)
			before[part] = place
		end
	end
	ground.draw(KingpinShots.SHOTS[1], 1, CFrame.new())
	for _, part in made do
		assert(where[part] == away, "a piece of the broken ground lies there before the crate strikes")
	end
end

-- The sky hangs on cards, and once more on meshes behind them, for devices that don't draw the cards. Roblox draws a mesh that is half
-- see-through over the cards, and darker than they are: in Studio on 2026-12-25 the sky blinked where the comet starts to fall. The
-- approved film gets dark evenly there. So a mesh is there or it isn't.
do
	local kit = stubs.FilmKit
	local shown: { [any]: boolean } = {}
	local groups: { [string]: any } = {}
	local meshes: { any } = {}
	kit.group = function(_, name: string): any
		groups[name] = { name = name }
		return groups[name]
	end
	kit.show = function(_, group: any, isShown: boolean)
		shown[group] = isShown
	end
	kit.part = function(): any
		return {}
	end
	kit.face, kit.image, kit.dot = kit.part, kit.part, kit.part
	kit.cardBrightness = function(): number
		return 1
	end
	-- Here a mesh has the color of its share of light.
	kit.unlit = function(_, share: any): any
		return share
	end
	local camera = { CFrame = CFrame.new() }
	local sky = open("src/client/FilmSky.luau").new({
		kit = {
			frame = CFrame.new(),
			picture = function() end,
			pane = function(): any
				local mesh: any = {}
				table.insert(meshes, mesh)
				return mesh
			end,
		},
	}, camera)
	local day, fall = KingpinShots.SHOTS[1], KingpinShots.SHOTS[2]
	assert(day.name == "day" and fall.name == "fall", "the film starts with the day and the fall")
	for i = 0, math.floor(day.long * 60) do
		sky.behind(day, i / 60)
		local isBehind = false
		for _, mesh in meshes do
			local part = mesh.Parent
			assert(part.Transparency == 0 or part.Transparency == 1, `a sky is half there at {i / 60} s`)
			isBehind = isBehind or (part.Parent == groups["Sky-day"] and part.Transparency == 0)
		end
		assert(isBehind and shown[groups["Sky-day"]], `the day's sky is missing at {i / 60} s`)
	end
	for _, t in { 0, 0.1, 0.2, 0.3 } do
		sky.behind(fall, t, Vector3.new(0, 1, 0))
		assert(
			shown[groups["Sky-night"]] and not shown[groups["Sky-day"]],
			`the comet falls through two skies at {t} s`
		)
	end
end

-- The sun behind the gun is seen on the metal, and Roblox has no light from one below the horizon. In Studio on 2026-12-25 it sank
-- through it at 21.03 s, and half of the gun went dark in one picture.
do
	stubs.FilmTracks, stubs.KingpinLamps, stubs.KingpinLooks = FilmTracks, KingpinLamps, KingpinLooks
	stubs.KingpinShots, stubs.IndoorLight = KingpinShots, open("src/shared/IndoorLight.luau")
	local FilmLight = open("src/client/FilmLight.luau")
	local lastWay, lastStrength = nil :: any, 0
	for i = math.ceil(17.45 * 60), math.floor(22.29 * 60) do
		local seconds = i / 60
		local way, strength = FilmLight.sun(KingpinShots.light(seconds))
		if lastWay then
			assert(math.abs(strength - lastStrength) < 0.1, `the gun's sun jumps to {strength} at {seconds} s`)
			local turned = math.deg(math.acos(math.clamp(way:Dot(lastWay), -1, 1)))
			assert(turned < 1 or strength + lastStrength < 0.1, `the gun's sun jumps {turned} degrees at {seconds} s`)
		end
		lastWay, lastStrength = way, strength
	end
end

-- Roblox lights a piece in another way once the camera is farther from it than 1.075 times the diagonal of its box in the world, tried
-- out in Studio on 2026-12-26. Beams, piers and the ground jumped from dark to bright like that. So a piece of the yard that the
-- camera passes at that distance, while it is in the picture, has to be swapped for a copy whose box is 2,040 studs wide, and the
-- camera has to stay near enough to those. The numbers are those of models/map/yard_pieces.luau on the yard's branch: each piece's
-- box, its middle in the axes of its bay, and whether it stands between two bays.
do
	local CHANGES, WIDE = 1.075, Vector3.new(2040, 2040, 2040)
	local PIECES = {
		YardGate = { box = Vector3.new(636.7, 440, 75), at = Vector3.new(0, 220, 3180.5) },
		YardGateOver = { box = Vector3.new(638.5, 145.5, 86), at = Vector3.new(0, 421.7, 3175) },
		YardMast = { box = Vector3.new(206, 710.6, 86.7), at = Vector3.new(0, 355.3, 3183.6), beside = 0.5 },
		YardTower = { box = Vector3.new(155.1, 670, 135.3), at = Vector3.new(0, 335, 3156.4), beside = -0.5 },
		YardTowerGlass = { box = Vector3.new(96.8, 32, 84.4), at = Vector3.new(0, 506, 3163.8), beside = -0.5 },
		YardRoad = { box = Vector3.new(228.5, 0, 360), at = Vector3.new(0, 0, 980) },
		YardGroundA = { box = Vector3.new(421.5, 0, 980), at = Vector3.new(0, 0, 1650) },
		YardGroundB = { box = Vector3.new(630.7, 0, 1062), at = Vector3.new(0, 0, 2671) },
	}
	local function isSeen(seen: View, spot: any, box: any, turn: any): boolean
		local low, high, left, right = math.huge, -math.huge, math.huge, -math.huge
		for corner = 0, 7 do
			local at = spot
				+ turn:VectorToWorldSpace(
					Vector3.new(
						(corner % 2 - 0.5) * box.X,
						(corner // 2 % 2 - 0.5) * box.Y,
						(corner // 4 - 0.5) * box.Z
					)
				)
			local own = seen.place:PointToObjectSpace(at)
			if own.Z < -1 then
				local x, y = own.X / -own.Z / seen.tan, own.Y / -own.Z / seen.tan
				low, high, left, right = math.min(low, y), math.max(high, y), math.min(left, x), math.max(right, x)
			end
		end
		return low < 1 and high > -1 and left < 1.78 and right > -1.78
	end
	local found: { [string]: boolean } = {}
	for _, one in KingpinShots.SHOTS do
		-- The fire of the strike covers the yard until 7.6 s, and the hole's glow until 22.6 s.
		if one.place ~= "yard" and one.place ~= "out" then
			continue
		end
		local out = if one.place == "out" then KingpinShots.OUT else 0
		local shot = shots[one.name]
		for name, piece in PIECES do
			for beside = -1, 1 do
				local turn = CFrame.Angles(0, math.rad((beside + (piece.beside or 0)) * 11.25), 0)
				local spot = turn * piece.at + Vector3.new(0, 0, out - 2642)
				for gate = 0, 14, 2 do
					-- The box in the world is wider for a bay that lies askew.
					local way = math.rad((gate + beside + (piece.beside or 0)) * 11.25)
					local across, along = math.abs(math.cos(way)), math.abs(math.sin(way))
					local reach = CHANGES
						* Vector3.new(
							across * piece.box.X + along * piece.box.Z,
							piece.box.Y,
							along * piece.box.X + across * piece.box.Z
						).Magnitude
					local was: boolean? = nil
					for i = math.ceil(math.max(one.at, 7.6) * 60), math.floor((one.at + one.long) * 60) do
						if one.place == "out" and i < 22.6 * 60 then
							continue
						end
						local seen = view(shot, (i / 60 - one.at) * shot.rate)
						local away = (seen.place.Position - spot).Magnitude
						local isFar = away > reach
						if was ~= nil and was ~= isFar and isSeen(seen, spot, piece.box, turn) then
							found[name] = true
							assert(
								table.find(KingpinShots.WIDE[one.place], name),
								`{name} changes its light at {i / 60} s, {away} studs away`
							)
							assert(away < CHANGES * WIDE.Magnitude - 100, `the copy of {name} is too far at {i / 60} s`)
						end
						was = isFar
					end
				end
			end
		end
	end
	-- What Studio's recordings showed: these did jump.
	for _, name in { "YardGate", "YardGateOver", "YardMast", "YardTower", "YardRoad" } do
		assert(found[name], `{name} never changes its light, so this test looks at the wrong place`)
	end
end

-- The rocks and rods that the crate throws up tumble down and stay as they land: none of them flips at once.
do
	local tumbling = { { "rocks", 240 }, { "loose", 14 } }
	local last: { [string]: CFrame } = {}
	for i = math.ceil(7.5 * 60), math.floor(10.3 * 60) do
		local seconds = i / 60
		local shot = if seconds < 7.9 then shots.s_wide elseif seconds < 9.65 then shots.s_land else shots.s_lock
		local x = (seconds - shot.a) * shot.rate
		for _, kind in tumbling do
			for k = 0, kind[2] - 1 do
				local name = `{kind[1]} {k + 1}`
				local turn = FilmTracks.pose(Vector3.zero, FilmTracks.turn(shot.track[kind[1] .. "q"], x, k * 4))
				local before = last[name]
				if before then
					local _, angle = before:ToObjectSpace(turn):ToAxisAngle()
					local degrees = math.deg(math.abs(angle))
					assert(math.min(degrees, 360 - degrees) < 20, `{name} flips by {degrees} degrees at {seconds} s`)
				end
				last[name] = turn
			end
		end
	end
end

print("ok: nobody can see where one part of the crate's film ends")

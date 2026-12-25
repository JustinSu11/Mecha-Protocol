--!nocheck
-- The modeled pieces of the hangar's yard, as models/map/yard_look.luau places them by docs/maps/yard-look.md: the ground has no hole,
-- mechs don't stand knee-deep in what lies on it, every gate shows its number, and no mech walks into a model.
local roblox = require("@lune/roblox")
local GiantBayKit = require("../.lune/giantBayKit")
local list = require("../models/map/yard_pieces")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- From the middle of the yard, in studs: where the ground starts under the stage, and the gates.
local INNER, EDGE = 330, 3202
-- What a mech steps over without anyone noticing.
local FLAT = 1
-- The lowest thing that may hang over a gate, which is 350 high. The game hides nothing that comes lower.
local OVER = 332

local yard = GiantBayKit.whole(function(place)
	for _, name in { "Perimeter", "Distant foundry", "Elevator" } do
		local model = roblox.Instance.new("Model")
		model.Name = name
		model.Parent = place
	end
	-- One of the watch towers that stood on the old roof.
	local tower = roblox.Instance.new("Model")
	tower.Name = "Tower"
	tower.Parent = place.Perimeter
end)
local ring = yard.HangarRing
GiantBayKit.dresser("yard_look", list)(yard)
local look = ring.YardLook

assert(look.ModelStreamingMode == roblox.Enum.ModelStreamingMode.Persistent, "The far side of the yard is missing")
assert(#yard.Perimeter:GetChildren() == 0, "The watch towers of the old roof stand between the new ones")
assert(GiantBayKit.services.ServerStorage.HangarLeftovers["Old Tower"], "The old watch towers are lost")

-- Which plain part is solid where a model stands, and how far their middles may be apart, seen from above.
local SOLID = {
	CoverBlock = { "YardCover", 1 },
	CoverWall = { "YardCover", 1 },
	TargetRound = { "TargetCircle", 20 },
	StageTower = { "StageColumn", 20 },
	YardTower = { "YardTower", 20 },
	YardMast = { "YardMast", 20 },
	YardSpeaker = { "YardSpeaker", 1 },
}
-- Mechs step over a crash barrier.
local LOW = { PropBarrier = true }

local signs, ground = {}, {}
local grounds = { YardPlaza = true, YardRoad = true, YardGroundA = true, YardGroundB = true }
for slot = 1, 32 do
	signs[slot] = { wall = {}, floor = {} }
	ground[slot] = {}
end
for _, part in look:GetChildren() do
	assert(part.Anchored and not part.CanCollide and not part.CanQuery, `{part.Name} is solid`)
	local at = part.CFrame.Position
	-- The bay in front of which it is, and where it is in the axes of that bay.
	local slot = math.round(math.deg(math.atan2(at.X, at.Z)) / 11.25) % 32 + 1
	local box = GiantBayKit.boxOf(GiantBayKit.turn(slot), part)
	local digit = string.match(part.Name, "^Mark(%d)$") or string.match(part.Name, "^YardFar(%d)$")
	if digit then
		local x = GiantBayKit.turn(slot):PointToObjectSpace(at).X
		-- Whoever looks at the gate has x to the left.
		table.insert(signs[slot][if at.Y > 200 then "wall" else "floor"], { digit = digit, x = -x })
	end
	if part:HasTag("Overhead") then
		assert(box.low.Y > OVER, `{part.Name} would vanish at {box.low.Y} studs, beside a mech and not over it`)
	end
	if grounds[part.Name] then
		table.insert(ground[slot], box)
	end
	local out = Vector3.new(at.X, 0, at.Z).Magnitude
	if box.low.Y < OVER and out > INNER + 20 and out < EDGE - 150 and box.high.Y > FLAT and not LOW[part.Name] then
		assert(SOLID[part.Name], `{part.Name} stands {box.high.Y} studs high in the yard, and mechs walk through it`)
	end
	local behind = SOLID[part.Name]
	if behind then
		local closest = math.huge
		for _, plain in ring.Yard:GetChildren() do
			if plain.Name == behind[1] and plain.CanCollide then
				assert(plain.Transparency == 1, `The plain {plain.Name} shows through the model`)
				local gap = plain.CFrame.Position - at
				closest = math.min(closest, Vector3.new(gap.X, 0, gap.Z).Magnitude)
			end
		end
		assert(closest <= behind[2], `{part.Name} is {closest} studs from the closest {behind[1]}`)
	end
end

for slot = 1, 32 do
	for place, digits in signs[slot] do
		table.sort(digits, function(a, b)
			return a.x < b.x
		end)
		local shown = ""
		for _, item in digits do
			shown ..= item.digit
		end
		assert(shown == string.format("%02d", slot), `The {place} of gate {slot} shows {shown}`)
	end
	-- From the stage to the gate, one piece of ground starts where the last one ends, and all are as high as the plain floor.
	table.sort(ground[slot], function(a, b)
		return a.low.Z < b.low.Z
	end)
	local reached = INNER
	for _, box in ground[slot] do
		assert(box.low.Z <= reached + 0.01, `The ground has a hole in front of gate {slot}, {reached} studs out`)
		assert(box.high.Y >= 0 and box.high.Y < 0.2, `The ground lies {box.high.Y} studs over the feet of a mech`)
		reached = box.high.Z
	end
	assert(math.abs(reached - EDGE) < 0.01, `The ground ends {reached} studs out in front of gate {slot}`)
end

-- Weak phones see nothing whose box is more than 500 studs away, so the box of every piece of the far backdrop is around every place
-- where a camera can be: to the outer wall of the hangar, and as high as mechs fly over the stage.
local WALL, FLY = 4480, 1200
-- Where the digits are drawn in their meshes: in the middle over the gate.
local OVER_GATE = Vector3.new(0, 412, 3142.4)
local seen = { YardFarBays = {}, YardFarOver = {}, YardFarStage = {} }
for digit = 0, 9 do
	seen[`YardFar{digit}`] = {}
end
for _, part in look:GetChildren() do
	local slots = seen[part.Name]
	if not slots then
		continue
	end
	local mesh, piece = part:FindFirstChildOfClass("SpecialMesh"), list.pieces[part.Name]
	local size = Vector3.new(table.unpack(piece.size)) * mesh.Scale
	local middle = part.CFrame * CFrame.new(mesh.Offset)
	for turn = 0, 315, 45 do
		for _, high in { 5, FLY } do
			local eye = CFrame.Angles(0, math.rad(turn), 0) * Vector3.new(0, high, WALL)
			local at = middle:PointToObjectSpace(eye)
			assert(
				math.abs(at.X) <= size.X / 2 and math.abs(at.Y) <= size.Y / 2 and math.abs(at.Z) <= size.Z / 2,
				`{part.Name} vanishes for a camera at {eye}`
			)
		end
	end
	assert(not part.CastShadow, `{part.Name} throws a shadow over the hangar`)
	assert(part.Material ~= roblox.Enum.Material.SmoothPlastic, `{part.Name} mirrors the sun`)
	-- One piece stands for two bays.
	local way = middle.LookVector * -1
	slots[math.round(math.deg(math.atan2(way.X, way.Z)) / 11.25) % 32 + 1] = true
	if part.Name == "YardFarOver" or piece.sheet == "farMarks" then
		assert(part:HasTag("Overhead"), `{part.Name} covers a tall mech in its gate`)
	end
	if piece.sheet == "farMarks" then
		local drawn = middle * CFrame.new(OVER_GATE - Vector3.new(table.unpack(piece.middle)) * mesh.Scale)
		assert((drawn.Position - part.CFrame.Position).Magnitude < 0.1, `{part.Name} is drawn beside its place`)
	end
end
for slot = 1, 31, 2 do
	assert(seen.YardFarBays[slot] and seen.YardFarOver[slot], `Bays {slot} and {slot + 1} are missing from far away`)
end
assert(seen.YardFarStage[1], "The stage is missing from far away")

-- The strips for text look out over the yard, like the screens over them.
local strips = 0
for _, part in look:GetChildren() do
	if part.Name == "StageStrip" then
		strips += 1
		assert(part:HasTag("StageStrip"), "The game can't find a strip")
		local at = part.CFrame.Position
		assert(part.CFrame.LookVector:Dot(Vector3.new(at.X, 0, at.Z).Unit) > 0.999, "A strip looks the wrong way")
	end
end
local screens = 0
for _, part in ring.Yard:GetChildren() do
	screens += if part:HasTag("StageScreen") then 1 else 0
end
assert(screens == 4, `The game finds {screens} of the four screens`)
assert(strips == 4, `The stage has {strips} strips for text`)

print(`ok: the yard shows {#look:GetChildren()} pieces, all 32 gates have their number, and no mech walks into a model`)

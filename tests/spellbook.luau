-- Plays the spellbook hover pad with the real client code. What it should do comes from Justin on 2026-12-22: "minimal
-- movement/animation", no loose pages, "the book can go on top of the part facing up", and "Keep the rune circle under the hover pad
-- but not the big one", so each pad has its own.
local fs = require("@lune/fs")
local Designs = require("../src/shared/Designs")
local MechLayout = require("../src/shared/MechLayout")
local Motion = require("../src/shared/Spellbook")
local Parts = require("../src/shared/Parts")
local ShowpieceStage = require("../.lune/showpieceStage")

local part = assert(Parts.list[Motion.ID], "The book is on a part that doesn't exist")
local first = Parts.list.ForbiddenHoverPad
assert(Parts.jobs[Motion.ID] == "HoverPad" and part.grade == 12, "It is the second Forbidden hover pad")
assert(Designs.list.ForbiddenHoverPad[1].set == "Forbidden Knowledge", "Its set is the one Justin saw it with")
for _, stat in { "speed", "carry", "health", "weight", "hold", "power" } do
	assert(part[stat] == first[stat], `Its {stat} differs from the first design's`)
end

-- On the side of a mech the book faces up, and nothing sits on it.
assert(part.mount == "Left" and first.mount == "Top", "The part holds on with the wrong side")
for face = 1, 6 do
	for turn = 0, 3 do
		local spot = MechLayout.gridSpot(Motion.ID, { x = 0, y = 0, z = 0 }, face, turn)
		-- Its left side always points at the mech, so its top never does.
		assert(math.abs(spot.up.x * spot.right.x + spot.up.y * spot.right.y + spot.up.z * spot.right.z) < 1e-6)
	end
end

-- The model and the movement come from the same bones.
local script = fs.readFile("models/parts/ForbiddenHoverPad2.py")
local bones = {}
for name in Motion.bones do
	table.insert(bones, name)
	assert(
		script:find(`"{name:gsub("%d", "")}`, 1, true) or script:find("Page{k + 1}", 1, true),
		`The model has no {name}`
	)
end

local Vector3 = require("@lune/roblox").Vector3

local function turn(name: string, now: number): number
	return select(4, Motion.move(name, now))
end

-- The page starts flat on one half and ends flat on the other, with both halves tilted up by 0.2 as in the preview.
for page = 0, 7 do
	local start, stop = page * 7 + 0.5, page * 7 + 4.5
	assert(math.abs(turn("Page1", start) - turn("Near", start)) < 1e-6, "The page doesn't lie on the near half")
	local flat = turn("Page1", stop) + math.pi - 2 * 0.2 - turn("Far", stop)
	assert(math.abs(flat) < 1e-6, `The page ends {flat} radians off the far half`)
	assert(
		math.abs(turn("Page2", start)) < 1e-6 and math.abs(turn("Page2", stop)) < 1e-6,
		"The page is bent while it lies"
	)
end
-- It turns slowly: never faster than one and a half radians in half a second.
for i = 0, 560 do
	local now = i / 10
	if now % 7 < 6 then
		assert(math.abs(turn("Page1", now + 0.5) - turn("Page1", now)) < 1.5, "The page snaps over")
	end
	-- The rest only breathes.
	assert(math.abs(turn("Near", now)) < 0.07 and math.abs(turn("Far", now)) < 0.07, "The book flaps")
end
-- Nothing jumps when it starts over.
local ring = select(5, Motion.move("Ring", Motion.SECONDS)) / (2 * math.pi)
assert(math.abs(ring - math.round(ring)) < 1e-6, "The ring jumps when it starts over")
assert(math.abs(turn("Near", Motion.SECONDS) - turn("Near", 0)) < 1e-6, "The book jumps when it starts over")

-- The real client: a mech with four pads has four circles, also on the ones that don't move.
local stage = ShowpieceStage.new()
local circle, glow, detail = stage.new("Model"), stage.new("Folder"), stage.new("Folder")
circle.Name, glow.Name, detail.Name = "RuneCircle", "Glow", "Detail"
for _, folder in { glow, detail } do
	local mesh = stage.new("MeshPart")
	mesh.Parent, folder.Parent = folder, circle
end
circle.Parent = stage.models
-- The runes that hang under a pad are 7 studs high.
local fall, runes, hanging = stage.new("Model"), stage.new("Folder"), stage.new("MeshPart")
fall.Name, runes.Name, hanging.Size = "RuneFall", "Detail", Vector3.new(16, 7, 16)
hanging.Parent, runes.Parent, fall.Parent = runes, fall, stage.models
stage.load("ShowpiecePlayer").start()
stage.load("GroundCircles").start()
local pads = {}
for i = 1, 4 do
	pads[i] = stage.add(Motion.ID, 40 + i * 20, bones)
end
stage.run(0.5)

local function circles(): { any }
	local found = {}
	for _, folder in stage.world:GetChildren() do
		if folder.Name == "GroundCircles" then
			for _, piece in folder:GetChildren() do
				if piece.Name == "Glow" then
					table.insert(found, piece)
				end
			end
		end
	end
	return found
end
local found = circles()
assert(#found == 4, `Four pads have {#found} rune circles`)
for _, pad in pads do
	local isUnder = false
	for _, piece in found do
		local off = piece.CFrame.Position - pad.block.Position
		isUnder = isUnder
			or (Vector3.new(off.X, 0, off.Z).Magnitude < 0.01 and math.abs(piece.CFrame.Position.Y + 20) < 0.5)
	end
	assert(isUnder, "A pad has no circle on the ground under it")
end
-- The runes hang right under a pad, but not when they would reach into the ground.
local function hangs(ground: number): boolean
	stage.ground = ground
	stage.run(0.5)
	local count, isSeen = 0, true
	for _, folder in stage.world:GetChildren() do
		for _, piece in if folder.Name == "GroundCircles" then folder:GetChildren() else {} do
			if piece.Name == "Detail" and piece.Size and piece.Size.Y == 7 then
				count += 1
				isSeen = isSeen and piece.Transparency == 0
				assert(
					math.abs(piece.CFrame.Position.Y + 4 + 3.5) < 0.01,
					"The runes don't hang from the pad's underside"
				)
			end
		end
	end
	assert(count == 4, `{count} of 4 pads have falling runes`)
	return isSeen
end
local usual = stage.ground
assert(hangs(usual), "The runes under a pad are gone")
assert(not hangs(9), "The runes stick in the ground")
assert(hangs(usual), "The runes don't come back")
-- While a pad is see-through for the aim, so are its runes and its circle. The other pads keep theirs.
local function faded(): number
	local count = 0
	for _, folder in stage.world:GetChildren() do
		for _, piece in if folder.Name == "GroundCircles" then folder:GetChildren() else {} do
			count += if (piece.LocalTransparencyModifier or 0) > 0.9 then 1 else 0
		end
	end
	return count
end
pads[1].skin.PrimaryPart.LocalTransparencyModifier = 0.98
stage.run(1 / 60)
assert(faded() == 3, "The runes of a pad stay in the way of the aim")
pads[1].skin.PrimaryPart.LocalTransparencyModifier = 0
stage.run(1 / 60)
assert(faded() == 0, "The runes don't come back after the aim")
-- They follow a pad between two looks at the ground.
pads[1].block.Position = Vector3.new(63, 0, 5)
stage.run(1 / 60)
local follows = false
for _, piece in circles() do
	follows = follows or (piece.CFrame.Position - Vector3.new(63, -20, 5)).Magnitude < 0.5
end
assert(follows, "The circle stays behind")
-- High in the air there is no circle, and a cloaked mech gives itself away with nothing.
pads[2].mech.attributes.Cloaked = true
stage.run(1 / 60)
assert(#circles() == 3, "A cloaked mech still has its rune circle")
stage.ground = 60
stage.run(0.5)
assert(#circles() == 0, "A pad high in the air still has a circle")
print("ok: the spellbook's page, book, ring, side and rune circles")

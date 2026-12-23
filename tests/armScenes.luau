--!strict
-- The effect of a punching arm hangs on the piece of the arm it belongs to, and an arm on the left shows the mirror image.
local roblox = require("@lune/roblox")
local ShowpieceKit = require("../src/shared/ShowpieceKit")
local ShowpieceScenes = require("../src/shared/ShowpieceScenes")
local ShowpieceStage = require("../.lune/showpieceStage")
local CFrame = roblox.CFrame
local PIECES = { "Upper", "Fore", "Hand" }

local arms: { ShowpieceKit.Scene } = {}
for id, scene in ShowpieceScenes do
	if id:find("Fist$") then
		table.insert(arms, scene)
	end
end
assert(#arms == 6, `{#arms} arms have an effect, and only the six grades from Warlord up should`)

for _, scene in arms do
	local id = scene.ID
	assert(table.find(PIECES, scene.hangs or ""), `The effect of {id} doesn't move with the arm`)
	local left = ShowpieceKit.mirror(scene)
	assert(left == ShowpieceKit.mirror(scene), `{id} gets a new mirror image each time`)
	for i, look in scene.air do
		local own = left.air[i]
		assert(not look.hangs or table.find(PIECES, look.hangs), `{id} has something on {look.hangs}`)
		assert(own.at[1] == -look.at[1] and own.at[2] == look.at[2] and own.at[3] == look.at[3], `{id}: {look.name}`)
		assert(own.hangs == look.hangs, `{id}: {look.name} hangs on another piece on the left`)
	end
	for name in scene.bones do
		for _, now in { 0, 3.7, 50 } do
			local x, y, z, a, b, c = scene.move(name, now, 0)
			local mx, my, mz, ma, mb, mc = left.move(name, now, 0)
			assert(mx == -x and my == y and mz == z and ma == a and mb == -b and mc == -c, `{id}: {name} on the left`)
		end
	end
end

-- The real client: one arm on each side, whose hand is somewhere else than its forearm.
local stage = ShowpieceStage.new()
for _, name in { "WarlordFist", "WarlordFistFull" } do
	local model = stage.new("Model")
	model.Name, model.Parent = name, stage.models
end
stage.load("ShowpiecePlayer").start()
for side, isLeft in { false, true } do
	local made = stage.add("WarlordFist", 60 * side, {})
	made.block.isLeft = isLeft
	local pieces = {}
	for i, name in PIECES do
		local piece = stage.new("Part")
		piece.Name, piece.CFrame, piece.Parent = name, CFrame.new(60 * side, -20 * i, 0), made.block
		pieces[name] = piece
	end
	stage.run(1)
	local shown = assert(made.block:FindFirstChild("Showpiece"), "The arm shows no effect")
	local held = {}
	for _, item in shown:GetDescendants() do
		if item:IsA("Weld") then
			held[item.Part0] = true
		end
	end
	assert(held[pieces.Hand] and held[pieces.Fore], "The effect doesn't hang on the hand and the forearm")
end
print("ok: the effects of the arms move with their pieces, mirrored on the left")

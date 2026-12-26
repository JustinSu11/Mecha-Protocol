--!strict
-- The movements of a crate film are stored as whole numbers, each as its step from the moment before. Read back, they
-- have to be where they were, also between two moments and past the end.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local FilmTracks = luau.load(fs.readFile("src/shared/FilmTracks.luau"), {
	environment = setmetatable({ CFrame = roblox.CFrame, Vector3 = roblox.Vector3 }, { __index = getfenv() }),
})()

-- Two columns that jump farther than a whole number of 16 bits reaches in one step.
local columns = { { -30000, 30000, 30001, -5 }, { 0, 250, 500, 750 } }
local AT, WORTH = 6, 0.01
local blob = buffer.create(AT + 16)
for c, column in columns do
	local before = 0
	for i, value in column do
		buffer.writei16(blob, AT + ((c - 1) * 4 + i - 1) * 2, (value - before + 32768) % 65536 - 32768)
		before = value
	end
end
local track = FilmTracks.openTrack(blob, { at = AT, n = 4, w = 2, k = WORTH })
local function isNear(value: number, wanted: number): boolean
	return math.abs(value - wanted) < 1e-6
end
for c, column in columns do
	for i, value in column do
		assert(isNear(FilmTracks.at(track, i - 1, c - 1), value * WORTH), `moment {i} of column {c} moved`)
	end
end
assert(isNear(FilmTracks.at(track, 1.5, 1), 3.75), "halfway between two moments isn't in the middle")
assert(isNear(FilmTracks.at(track, 99, 1), 7.5), "after the last moment things don't stay where they were")
assert(isNear(FilmTracks.at(track, -1, 1), 0), "before the first moment things aren't at their start")

-- Numbers that need all their digits, such as the camera's place, are stored as they are.
local plain = buffer.create(16)
for i, value in { 1.25, -2.5, 3.75, 10 } do
	buffer.writef32(plain, (i - 1) * 4, value)
end
local camera = FilmTracks.openTrack(plain, { at = 0, n = 2, w = 2 })
assert(FilmTracks.at(camera, 0, 1) == -2.5 and FilmTracks.at(camera, 1, 0) == 3.75, "the camera's numbers got mixed up")
print("ok: a crate's film moves as it was recorded")

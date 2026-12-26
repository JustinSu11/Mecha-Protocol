--!strict
local Archive = require("../src/shared/Archive")
local BuildRules = require("../src/shared/BuildRules")
local Parts = require("../src/shared/Parts")
local StarterKit = require("../src/shared/StarterKit")
local serde = require("@lune/serde")

local function stored(value: unknown): unknown
	return serde.decode("json", serde.encode("json", value))
end

-- Weeks start on Monday at 00:00 UTC. 5 January 1970 was a Monday.
local monday = 4 * 86400
assert(Archive.week(monday) == 0 and Archive.week(monday - 1) == -1, "A week starts on Monday at midnight")
assert(Archive.week(monday + 7 * 86400 - 1) == 0 and Archive.week(monday + 7 * 86400) == 1)
-- Monday 14 December 2026 00:00 UTC.
assert(Archive.week(1797206400) == Archive.week(1797206400 + 6 * 86400 + 86399))
assert(Archive.week(1797206400) == Archive.week(1797206400 - 1) + 1)

-- Names are trimmed and limited to 30 characters.
assert(Archive.readName("  Spinner  ") == "Spinner")
assert(Archive.readName(string.rep("a", 30)) and not Archive.readName(string.rep("a", 31)))
assert(not Archive.readName("   ") and not Archive.readName(5) and not Archive.readName(nil))
-- A client can send a name of any length. Reading it must not hold the server up.
local began = os.clock()
assert(not Archive.readName("a" .. string.rep(" ", 20000) .. "b"))
assert(os.clock() - began < 0.5, "Reading a long name took too long")

-- Uploads survive storage, and broken or repeated ones are left out.
local build = StarterKit.build
local uploads = Archive.readUploads(stored({
	{ slot = 1, id = "first", name = "Walker", build = build, copies = 7 },
	{ slot = 1, name = "Same slot", build = build },
	{ slot = 11, name = "Too far", build = build },
	{ slot = 2, name = "", build = build },
	{ slot = 3, name = "Not a build", build = { 5 } },
	"junk",
}))
assert(#uploads == 1 and uploads[1].name == "Walker" and #uploads[1].build == #build and uploads[1].copies == 7)
assert(#Archive.readUploads(nil) == 0 and #Archive.readUploads("x") == 0)

-- New uploads take the lowest free slot, up to 10.
assert(Archive.freeSlot(uploads) == 2)
local full: { Archive.Upload } = {}
for slot = 1, 10 do
	table.insert(full, { slot = slot, id = `id{slot}`, name = "x", build = build, copies = 0 })
end
assert(Archive.freeSlot(full) == nil, "A player uploaded more than 10 builds")
table.remove(full)
assert(Archive.freeSlot(full) == 10, "A player couldn't upload a 10th build")

-- An old button can't reach a newer upload in the same slot, even with the same name and build.
assert(Archive.live(uploads, 1, "first") == uploads[1], "The upload the player saw is still there")
assert(not Archive.live(uploads, 1, "second") and not Archive.live(uploads, 2, "first"))
-- Uploads from before IDs existed get one that stays the same each time they are read.
local wrongIds: { unknown } = { false, 5, "", string.rep("a", 51) }
for _, wrong in wrongIds do
	local old = Archive.readUploads(stored({ { slot = 3, id = wrong, name = "Old", build = build, copies = 2 } }))
	assert(#old == 1 and old[1].id == "slot3" and old[1].copies == 2, "An old upload got lost")
	assert(Archive.readUploads(stored(old))[1].id == "slot3")
end
assert(Archive.readUploads(stored({ { slot = 3, name = "Old", build = build } }))[1].id == "slot3")
-- A second try finds the first upload.
local other = table.clone(build)
table.remove(other)
assert(Archive.existing(uploads, "Walker", build) == uploads[1])
assert(not Archive.existing(uploads, "Runner", build) and not Archive.existing(uploads, "Walker", other))

-- Three different players hide an upload. One player can't do it alone, and the reports are stored.
local reported = Archive.readUploads(stored({ { slot = 1, id = "a", name = "x", build = build, copies = 4 } }))[1]
assert(Archive.report(reported, 11) and not Archive.report(reported, 11), "One player's reports counted twice")
assert(Archive.report(reported, 22) and not Archive.isHidden(reported))
assert(not Archive.canSee(reported, 5, 11), "A reporter still saw the upload")
assert(Archive.canSee(reported, 5, 33) and Archive.canSee(reported, 5, 5))
reported = Archive.readUploads(stored({ reported }))[1]
assert(not Archive.report(reported, 22) and Archive.report(reported, 33) and Archive.isHidden(reported))
assert(not Archive.report(reported, 44), "The list of reporters kept growing")
assert(Archive.isHidden(Archive.readUploads(stored({ reported }))[1]), "A hidden upload came back")
assert(not Archive.canSee(reported, 5, 44) and Archive.canSee(reported, 5, 5), "Only the owner sees a hidden upload")

-- The time of an upload is stored with it.
local timed = Archive.readUploads(stored({ { slot = 1, id = "a", name = "x", build = build, copies = 0, at = 500 } }))
assert(timed[1].at == 500 and uploads[1].at == nil)

local function inSlot(id: string, copies: number, at: number): Archive.Upload
	return { slot = 1, id = id, name = "x", build = build, copies = copies, at = at }
end

-- A slow write can't leave the sorting behind the real count, or bring back an upload that was removed.
for _, ending in { 3, -1 } do
	local real: Archive.Upload? = inSlot("a", 1, 10)
	local sorted: number? = nil
	local function read(): Archive.Upload?
		return real
	end
	local slow = coroutine.create(function()
		local first = true
		Archive.settle(read, function(upload)
			if first then
				first = false
				coroutine.yield()
			end
			sorted = upload and upload.copies
		end)
	end)
	coroutine.resume(slow)
	real = if ending > 0 then inSlot("a", ending, 10) else nil
	Archive.settle(read, function(upload)
		sorted = upload and upload.copies
	end)
	coroutine.resume(slow)
	local wanted = if ending > 0 then ending else nil
	assert(coroutine.status(slow) == "dead" and sorted == wanted, `Sorted by {sorted} instead of {wanted}`)
end

-- A removal that pauses before it clears the list keeps a newer upload that took the slot and was copied.
do
	local real: Archive.Upload? = nil
	local sorted: number? = nil
	local paused = false
	local settled = Archive.settle(function()
		return real
	end, function(upload)
		if not paused then
			paused = true
			real, sorted = inSlot("b", 1, 20), 1
		end
		sorted = upload and upload.copies
	end)
	assert(settled and sorted == 1, "An old removal dropped the newer upload")
end

-- A slow write for an old upload can't give its time to the one that took its slot, though neither was copied.
do
	local real = inSlot("old", 0, 10)
	local time: number? = nil
	local settled = Archive.settle(function()
		return real
	end, function(upload)
		real = inSlot("new", 0, 31)
		time = upload and upload.at
	end)
	assert(settled and time == 31, `The new upload was sorted by {time}`)
end

-- An upload that gets hidden during a write is written again, though its ID and copies stay the same.
do
	local real = inSlot("a", 2, 10)
	local shown = false
	local settled = Archive.settle(function()
		return table.clone(real)
	end, function(upload)
		shown = upload ~= nil and not Archive.isHidden(upload)
		real.reporters = { 1, 2, 3 }
	end)
	assert(settled and not shown, "A hidden upload stayed in the list")
end

-- New copies during every try mean the list still needs another round.
do
	local copies = 0
	local settled = Archive.settle(function()
		return inSlot("a", copies, 10)
	end, function()
		copies += 1
	end)
	assert(not settled, "Nobody would repair the list")
end

-- Copying never gives parts: every copy past what the player owns is a ghost.
local ghosts = Archive.ghosts(build, StarterKit.owned)
assert(next(ghosts) == nil, "The starter build should have no ghosts for a new player")
local oneLeg = table.clone(StarterKit.owned)
oneLeg.JunkLeg = 1
ghosts = Archive.ghosts(build, oneLeg)
assert(build[7].id == "JunkLeg" and build[8].id == "JunkLeg")
assert(ghosts[8] and not ghosts[7], "Only the second leg is a ghost")
ghosts = Archive.ghosts(build, {})
assert(ghosts[7] and ghosts[8] and ghosts[#build], "With nothing owned, every part is a ghost")
-- Except the Scrap Frames bodies are built from, which every player has as many of as they like.
assert(build[1].id == "JunkFrame" and not ghosts[1] and not ghosts[2], "A free frame is a ghost")
-- A build with ghosts can't be saved.
assert(#BuildRules.problems(build, oneLeg) > 0)

-- Every movement part belongs to one type the archive can be filtered by.
assert(Archive.movesBy(build, "Leg") and not Archive.movesBy(build, "Wheel"))
for id, part in Parts.list do
	local types = 0
	for _, movement in Archive.MOVEMENT do
		types += if Archive.movesBy({ { id = id, parent = 0, snap = 0 } }, movement) then 1 else 0
	end
	assert(types == (if part.kind == "Movement" then 1 else 0), `{id} has {types} movement types`)
end

-- The leaderboard only offers a copy of the exact build, paint included.
local function changed(change: (BuildRules.Placed) -> ()): BuildRules.Build
	local copy = table.clone(build)
	local part = table.clone(build[2])
	change(part)
	copy[2] = part
	return copy
end
local function paint(coat: { number }): BuildRules.Build
	return changed(function(part)
		part.paint = coat
	end)
end
assert(Archive.same(build, table.clone(build)) and not Archive.same(build, paint({ 3, 0, 0 })))
assert(Archive.same(build, paint({ 0, 0, 0 })), "No paint and paint set to nothing are the same")
assert(not Archive.same(
	build,
	changed(function(part)
		part.finish = 3
	end)
), "A different finish is a different build")
assert(not Archive.same(
	build,
	changed(function(part)
		part.turn = 1
	end)
), "A part turned another way is a different build")
assert(not Archive.same(
	build,
	changed(function(part)
		part.cell = { x = 2, y = 0, z = 0 }
	end)
), "A part in another cell is a different build")
assert(not Archive.same(
	build,
	changed(function(part)
		part.face = 1
	end)
), "A part on another side is a different build")
local shorter = table.clone(build)
table.remove(shorter)
assert(not Archive.same(build, shorter))

-- The board starts over on Monday at 00:00 UTC. 1767571200 is Monday 2026-01-05.
assert(Archive.weekLeft(1767571200) == 7 * 86400, "A new week has seven days left")
assert(Archive.weekLeft(1767571200 - 1) == 1, "Sunday's last second is the last of the week")
assert(Archive.weekLeft(1767571200 + 3 * 86400 + 20 * 3600) == 3 * 86400 + 4 * 3600)

print("ok: weeks, names, uploads, slots, reused slots, second tries, ghosts and matching builds")

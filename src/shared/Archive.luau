--!strict
-- The rules of the build archive and the weekly leaderboard that both the server and the tablet use.
local BuildRules = require("./BuildRules")
local MechLayout = require("./MechLayout")
local Paint = require("./Paint")
local Parts = require("./Parts")
local UiText = require("./UiText")

local Archive = {}

-- One shared build. `slot` stays the same while it exists, so its copy count stays with it. Slots are used again after
-- a removal, but no two uploads ever have the same `id`. `at` is when it was uploaded, in seconds since 1970 UTC.
-- Uploads from before times were kept have none.
export type Upload = {
	slot: number,
	id: string,
	name: string,
	build: BuildRules.Build,
	copies: number,
	at: number?,
	-- The user IDs of the players who reported it, up to HIDDEN_AFTER.
	reporters: { number }?,
}

Archive.MAX_UPLOADS = 10
Archive.NAME_LENGTH = 30
Archive.BOARD_SIZE = 50

-- An upload is hidden once this many different players reported it, so one player alone can't hide a build.
local HIDDEN_AFTER = 3
local LONGEST_ID = 50
-- No name is longer than this in bytes, with room for spaces around it. Trimming a much longer text of spaces would
-- freeze the server.
local LONGEST_RAW = 200
local SETTLE_TRIES = 5
local WEEK = 7 * 24 * 60 * 60
-- 1 January 1970 was a Thursday, so weeks that start on Monday at 00:00 UTC start 4 days later.
local FIRST_MONDAY = 4 * 24 * 60 * 60

-- What the leaderboard tells a player about themselves. `place` is theirs if the list shows them, `score` is what they
-- have this week, and `last` is the score in the lowest place, if every place is taken.
function Archive.ownLine(place: number?, score: number, last: number?): string
	if place then
		return `You: #{place} with {UiText.number(score)}.`
	elseif score <= 0 then
		return "Play a match and damage other pilots to get on this board."
	elseif last and score <= last then
		-- One more than the last place, because a tie may not get them on.
		local missing = UiText.number(last - score + 1)
		return `You: {UiText.number(score)}. {missing} more to reach the top {Archive.BOARD_SIZE}.`
	end
	-- They earned enough since the list was read.
	return `You: {UiText.number(score)}. The list catches up in a few minutes.`
end

-- The number of the leaderboard week that `now`, in seconds since 1970 UTC, falls in.
function Archive.week(now: number): number
	return math.floor((now - FIRST_MONDAY) / WEEK)
end

-- Seconds until the leaderboard starts over.
function Archive.weekLeft(now: number): number
	return WEEK - (now - FIRST_MONDAY) % WEEK
end

-- A name a player typed, with spaces trimmed. Returns nothing if it is empty or too long.
function Archive.readName(raw: unknown): string?
	if type(raw) ~= "string" or #raw > LONGEST_RAW then
		return nil
	end
	local name = string.match(raw, "^%s*(.-)%s*$") or ""
	local length = utf8.len(name)
	return if length and length >= 1 and length <= Archive.NAME_LENGTH then name else nil
end

-- The ID of an upload, from a client or a data store. Returns nothing if it isn't one.
function Archive.readId(raw: unknown): string?
	return if type(raw) == "string" and #raw >= 1 and #raw <= LONGEST_ID then raw else nil
end

local function readReporters(raw: unknown): { number }?
	if type(raw) ~= "table" then
		return nil
	end
	local reporters: { number } = {}
	for _, id in raw :: { [unknown]: unknown } do
		if type(id) == "number" and not table.find(reporters, id) then
			table.insert(reporters, id)
		end
	end
	return reporters
end

function Archive.isHidden(upload: Upload): boolean
	local reporters = upload.reporters
	return reporters ~= nil and #reporters >= HIDDEN_AFTER
end

-- Whether `viewer` sees this upload of `owner`. Reporting one takes it out of the reporter's own lists at once.
function Archive.canSee(upload: Upload, owner: number, viewer: number): boolean
	if viewer == owner then
		return true
	end
	local reporters = upload.reporters or {}
	return not Archive.isHidden(upload) and not table.find(reporters, viewer)
end

-- Counts one player's report. Returns whether it changed anything.
function Archive.report(upload: Upload, reporter: number): boolean
	local reporters = upload.reporters or {}
	if Archive.isHidden(upload) or table.find(reporters, reporter) then
		return false
	end
	table.insert(reporters, reporter)
	upload.reporters = reporters
	return true
end

-- Reads a player's uploads from a data store without trusting them. Anything broken is left out.
function Archive.readUploads(raw: unknown): { Upload }
	local uploads: { Upload } = {}
	if type(raw) ~= "table" then
		return uploads
	end
	local taken: { [number]: boolean } = {}
	for _, item in raw :: { [unknown]: unknown } do
		if type(item) ~= "table" then
			continue
		end
		local data = item :: { [string]: unknown }
		local slot, name, build = data.slot, Archive.readName(data.name), MechLayout.read(data.build)
		local copies = if type(data.copies) == "number" and data.copies >= 0 then math.floor(data.copies) else 0
		if type(slot) == "number" and slot % 1 == 0 and slot >= 1 and slot <= Archive.MAX_UPLOADS then
			if name and build and not taken[slot] then
				taken[slot] = true
				-- Uploads from before IDs existed get one from their slot. New ones are random, so they never match it.
				local id = Archive.readId(data.id) or `slot{slot}`
				local at = if type(data.at) == "number" and data.at >= 0 then math.floor(data.at) else nil
				table.insert(uploads, {
					slot = slot,
					id = id,
					name = name,
					build = build,
					copies = copies,
					at = at,
					reporters = readReporters(data.reporters),
				})
			end
		end
	end
	return uploads
end

-- The lowest slot nobody uses, or nothing if the player has uploaded as many builds as they may.
function Archive.freeSlot(uploads: { Upload }): number?
	for slot = 1, Archive.MAX_UPLOADS do
		local used = false
		for _, upload in uploads do
			used = used or upload.slot == slot
		end
		if not used then
			return slot
		end
	end
	return nil
end

-- The upload in a slot, if it is still the one the player saw.
function Archive.live(uploads: { Upload }, slot: number, id: string): Upload?
	for _, upload in uploads do
		if upload.slot == slot and upload.id == id then
			return upload
		end
	end
	return nil
end

local function unchanged(a: Upload?, b: Upload?): boolean
	if not a or not b then
		return a == b
	end
	return a.id == b.id and a.copies == b.copies and Archive.isHidden(a) == Archive.isHidden(b)
end

-- Keeps a second list in step with one slot when several servers write at once. `read` gives the upload in that slot
-- now, or nothing if it is empty. A write can arrive late, so this checks again after each one. Returns whether the
-- list ended up in step. If not, try again later.
function Archive.settle(read: () -> Upload?, write: (Upload?) -> ()): boolean
	local upload = read()
	for _ = 1, SETTLE_TRIES do
		write(upload)
		local now = read()
		if unchanged(now, upload) then
			return true
		end
		upload = now
	end
	return false
end

-- An upload with the same name and build, so trying again after a failure doesn't make a second one.
function Archive.existing(uploads: { Upload }, name: string, build: BuildRules.Build): Upload?
	for _, upload in uploads do
		if upload.name == name and Archive.same(upload.build, build) then
			return upload
		end
	end
	return nil
end

-- The parts of a copied build the player can't use yet: each part past the number of copies they own.
-- The builder shows these as gray ghosts, and the build can't be saved until each is owned or removed.
function Archive.ghosts(build: BuildRules.Build, owned: { [string]: number }): { [number]: boolean }
	local ghosts: { [number]: boolean } = {}
	local used: { [string]: number } = {}
	for index, placed in build do
		used[placed.id] = (used[placed.id] or 0) + 1
		if used[placed.id] > BuildRules.have(owned, placed.id) then
			ghosts[index] = true
		end
	end
	return ghosts
end

-- The ways to move that the archive can be filtered by. Each is how the types of its parts end.
Archive.MOVEMENT = { "Leg", "Wheel", "Track", "Rotor", "Wing" }

-- Whether a build has a movement part of that type. Mechs can mix several.
function Archive.movesBy(build: BuildRules.Build, movement: string): boolean
	for _, placed in build do
		local part = Parts.list[placed.id]
		if part and part.kind == "Movement" and string.sub(Parts.jobs[placed.id], -#movement) == movement then
			return true
		end
	end
	return false
end

-- Whether two builds match part for part, paint and finish included.
function Archive.same(a: BuildRules.Build, b: BuildRules.Build): boolean
	if #a ~= #b then
		return false
	end
	for index, placed in a do
		local other = b[index]
		if placed.id ~= other.id or placed.parent ~= other.parent or placed.snap ~= other.snap then
			return false
		end
		local cell, otherCell = placed.cell, other.cell
		if placed.face ~= other.face or (cell == nil) ~= (otherCell == nil) then
			return false
		end
		if cell and otherCell and (cell.x ~= otherCell.x or cell.y ~= otherCell.y or cell.z ~= otherCell.z) then
			return false
		end
		if placed.half ~= other.half then
			return false
		end
		if (placed.finish or 0) ~= (other.finish or 0) or (placed.turn or 0) ~= (other.turn or 0) then
			return false
		end
		local coat, otherCoat = placed.paint or {}, other.paint or {}
		for channel in Paint.CHANNELS do
			if (coat[channel] or 0) ~= (otherCoat[channel] or 0) then
				return false
			end
		end
	end
	return true
end

return Archive

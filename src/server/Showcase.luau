--!strict
-- The build archive and the weekly leaderboard, shared by every server through data stores.
-- Each player has one record: their uploads, and the build that last earned them leaderboard score.
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")
local Archive = require(ReplicatedStorage.Shared.Archive)
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local MechLayout = require(ReplicatedStorage.Shared.MechLayout)
local WeeklyRewards = require(ReplicatedStorage.Shared.WeeklyRewards)

local Showcase = {}

-- What the tablet shows for one archive upload.
export type Entry = {
	owner: number,
	ownerName: string,
	slot: number,
	id: string,
	name: string,
	build: BuildRules.Build,
	copies: number,
	-- Only the owner still sees a hidden upload.
	hidden: boolean,
}
-- What the tablet shows for one leaderboard row. `archived` is the slot of the same build in the archive, and `id` is
-- the ID of that upload.
export type Row = {
	rank: number,
	owner: number,
	ownerName: string,
	score: number,
	build: BuildRules.Build?,
	archived: number?,
	id: string?,
	uploads: number,
}
export type Sort = "copies" | "newest"
-- `shown` earned score in `week`. `weeks` has the latest weeks they scored in, for the weekly rewards.
type Person = { uploads: { Archive.Upload }, shown: BuildRules.Build?, week: number?, weeks: { number } }

-- Lists and records are read again after this many seconds, to stay inside Roblox's data store limits.
local KEEP_FOR = 300
-- The most records that are kept at once, so looking up one ID after another can't fill the memory.
local MOST_KEPT = 500
-- Seconds to wait before each new try to repair the sorted lists or to note down a scored week.
local REPAIR_AFTER = { 5, 30, 120 }

local stores: {
	people: DataStore,
	copies: OrderedDataStore,
	newest: OrderedDataStore,
}? = nil
local people: { [number]: { time: number, person: Person } } = {}
local keptCount = 0
local names: { [number]: string } = {}
local lists: { [string]: { time: number, value: { unknown } } } = {}
-- What players who aren't on the list have scored in a week.
local scores: { [number]: { time: number, week: number, value: number } } = {}

local function reach()
	return assert(stores, "The archive's data stores couldn't be opened")
end

local function keyOf(owner: number): string
	return `user_{owner}`
end

local function entryKey(owner: number, slot: number): string
	return `{owner}_{slot}`
end

local function readPerson(raw: unknown): Person
	if type(raw) ~= "table" then
		return { uploads = {}, shown = nil, week = nil, weeks = {} }
	end
	local data = raw :: { [string]: unknown }
	local week = if type(data.week) == "number" then data.week else nil
	return {
		uploads = Archive.readUploads(data.uploads),
		shown = MechLayout.read(data.shown),
		week = week,
		weeks = WeeklyRewards.readWeeks(data.weeks, week),
	}
end

local function remember(owner: number, person: Person)
	if not people[owner] then
		if keptCount >= MOST_KEPT then
			table.clear(people)
			keptCount = 0
		end
		keptCount += 1
	end
	people[owner] = { time = os.clock(), person = person }
end

local function isFresh(owner: number): boolean
	local cached = people[owner]
	return cached ~= nil and os.clock() - cached.time < KEEP_FOR
end

-- Whether this player's uploads can be shown without reading the data store.
function Showcase.knows(owner: number): boolean
	return isFresh(owner)
end

-- Throws if the data store can't be reached. Callers wrap it in pcall.
local function personOf(owner: number): Person
	if isFresh(owner) then
		return people[owner].person
	end
	local raw = reach().people:GetAsync(keyOf(owner))
	local person = readPerson(raw)
	remember(owner, person)
	return person
end

local function nameOf(owner: number): string
	if not names[owner] then
		local ok, name = pcall(function()
			return Players:GetNameFromUserIdAsync(owner)
		end)
		names[owner] = if ok and type(name) == "string" then name else "Unknown pilot"
	end
	return names[owner]
end

-- Changes a player's record in one step. `change` gets what is stored and returns what to store.
local function update(owner: number, change: (Person) -> Person?): Person?
	local result: Person? = nil
	reach().people:UpdateAsync(keyOf(owner), function(raw: unknown)
		local person = change(readPerson(raw))
		result = person
		if not person then
			return nil
		end
		return { uploads = person.uploads, shown = person.shown, week = person.week, weeks = person.weeks }
	end)
	if result then
		remember(owner, result)
	end
	return result
end

local function slotOf(person: Person, slot: number): Archive.Upload?
	for _, upload in person.uploads do
		if upload.slot == slot then
			return upload
		end
	end
	return nil
end

-- The top entries of an ordered data store, read again only every few minutes.
local function top(name: string, store: OrderedDataStore): { unknown }
	local cached = lists[name]
	if cached and os.clock() - cached.time < KEEP_FOR then
		return cached.value
	end
	local page = store:GetSortedAsync(false, Archive.BOARD_SIZE):GetCurrentPage()
	lists[name] = { time = os.clock(), value = page }
	return page
end

-- Each entry of a sorted page as its key and number.
local function each(page: { unknown }): { { key: string, value: number } }
	local found = {}
	for _, item in page do
		if type(item) ~= "table" then
			continue
		end
		local data = item :: { [string]: unknown }
		if type(data.key) == "string" and type(data.value) == "number" then
			table.insert(found, { key = data.key, value = data.value })
		end
	end
	return found
end

function Showcase.start()
	local ok, problem = pcall(function()
		stores = {
			people = DataStoreService:GetDataStore("Archive"),
			copies = DataStoreService:GetOrderedDataStore("ArchiveCopies"),
			newest = DataStoreService:GetOrderedDataStore("ArchiveNewest"),
		}
	end)
	if not ok then
		warn(`The archive can't reach its data stores: {problem}`)
	end
end

-- Everything below throws when a data store call fails, so the remote can say "try again".

-- One player's uploads, as `viewer` may see them.
function Showcase.uploads(owner: number, viewer: number): { Entry }
	local entries: { Entry } = {}
	for _, upload in personOf(owner).uploads do
		local hidden = Archive.isHidden(upload)
		if not Archive.canSee(upload, owner, viewer) then
			continue
		end
		table.insert(entries, {
			owner = owner,
			ownerName = nameOf(owner),
			slot = upload.slot,
			id = upload.id,
			name = upload.name,
			build = upload.build,
			copies = upload.copies,
			hidden = hidden,
		})
	end
	return entries
end

-- The upload in a slot, as stored right now. Nothing if the slot is empty.
local function storedNow(owner: number, slot: number): Archive.Upload?
	local upload: Archive.Upload? = nil
	update(owner, function(person)
		upload = slotOf(person, slot)
		return nil
	end)
	return upload
end

-- Uploads from before times were kept only have one in the newest list. Keeps it before the entry is taken out.
local function keepTime(owner: number, slot: number, upload: Archive.Upload, at: number?)
	if upload.at or not at then
		return
	end
	update(owner, function(person)
		local live = Archive.live(person.uploads, slot, upload.id)
		if not live or live.at then
			return nil
		end
		live.at = at
		return person
	end)
end

-- Makes both sorted lists match what is stored in a slot. Returns whether it worked.
local function sortNow(owner: number, slot: number): boolean
	local ok, result = pcall(function()
		local key, s = entryKey(owner, slot), reach()
		return Archive.settle(function()
			return storedNow(owner, slot)
		end, function(upload)
			-- Hidden uploads would take up room that the lists need for the others.
			if not upload or Archive.isHidden(upload) then
				if upload then
					keepTime(owner, slot, upload, s.newest:GetAsync(key))
				end
				s.copies:RemoveAsync(key)
				s.newest:RemoveAsync(key)
				return
			end
			s.copies:SetAsync(key, upload.copies)
			-- The time comes from the upload itself, so a late repair never gives it the time of another one.
			if upload.at then
				s.newest:SetAsync(key, upload.at)
			elseif not s.newest:GetAsync(key) then
				s.newest:SetAsync(key, os.time())
			end
		end)
	end)
	if not ok then
		warn(`Sorting {owner}'s slot {slot} failed: {result}`)
	end
	return ok and result == true
end

-- Call after changing a slot. The change itself is already stored, so a failure here is repaired in the background.
local function sortSlot(owner: number, slot: number)
	if sortNow(owner, slot) then
		return
	end
	task.spawn(function()
		for _, seconds in REPAIR_AFTER do
			task.wait(seconds)
			if sortNow(owner, slot) then
				return
			end
		end
	end)
end

-- Shares a valid build under a name. Returns a problem to show, or nothing if it worked.
function Showcase.upload(player: Player, rawName: string, build: BuildRules.Build): string?
	local result = TextService:FilterStringAsync(rawName, player.UserId)
	local name = Archive.readName(result:GetNonChatStringForBroadcastAsync())
	if not name then
		return "That name can't be used"
	end
	local problem: string? = nil
	local slot: number? = nil
	local id, at = HttpService:GenerateGUID(false), os.time()
	update(player.UserId, function(person)
		local earlier = Archive.existing(person.uploads, name, build)
		if earlier then
			slot = earlier.slot
			return person
		end
		slot = Archive.freeSlot(person.uploads)
		if not slot then
			problem = `You already have {Archive.MAX_UPLOADS} uploads. Remove one first.`
			return nil
		end
		table.insert(person.uploads, { slot = slot, id = id, name = name, build = build, copies = 0, at = at })
		return person
	end)
	if slot and not problem then
		-- Uploading the same build again only repairs the lists, so it never moves up.
		sortSlot(player.UserId, slot)
		table.clear(lists)
	end
	return problem
end

-- Removes the upload the player saw. If the slot holds a newer one, that one stays.
function Showcase.remove(player: Player, slot: number, id: string)
	update(player.UserId, function(person)
		local upload = Archive.live(person.uploads, slot, id)
		local at = if upload then table.find(person.uploads, upload) else nil
		if not at then
			-- The list the player gets back should show what is stored now.
			remember(player.UserId, person)
			return nil
		end
		table.remove(person.uploads, at)
		return person
	end)
	sortSlot(player.UserId, slot)
	table.clear(lists)
end

-- The most copied or newest uploads, as `viewer` may see them.
function Showcase.browse(sort: Sort, viewer: number): { Entry }
	local s = reach()
	local page = top(sort, if sort == "copies" then s.copies else s.newest)
	local entries: { Entry } = {}
	for _, item in each(page) do
		local owner, slot = string.match(item.key, "^(%d+)_(%d+)$")
		local ownerId, slotNumber = tonumber(owner), tonumber(slot)
		local upload = if ownerId and slotNumber then slotOf(personOf(ownerId), slotNumber) else nil
		local listed = ownerId and upload and Archive.canSee(upload, ownerId, viewer) and not Archive.isHidden(upload)
		if ownerId and upload and listed then
			table.insert(entries, {
				owner = ownerId,
				ownerName = nameOf(ownerId),
				slot = upload.slot,
				id = upload.id,
				name = upload.name,
				build = upload.build,
				copies = upload.copies,
				hidden = false,
			})
		end
	end
	return entries
end

-- Gives back an uploaded build to copy, and counts the copy unless it is the player's own.
-- `id` is the upload the player picked. Returns nothing if it was removed or hidden since.
function Showcase.copy(player: Player, owner: number, slot: number, id: string): BuildRules.Build?
	local found: BuildRules.Build? = nil
	update(owner, function(person)
		local stored = Archive.live(person.uploads, slot, id)
		if stored and Archive.isHidden(stored) then
			stored = nil
		end
		found = stored and stored.build
		if not stored or owner == player.UserId then
			-- Other players on this server should see what is stored now.
			remember(owner, person)
			return nil
		end
		stored.copies += 1
		return person
	end)
	if found and owner ~= player.UserId then
		sortSlot(owner, slot)
	end
	return found
end

-- Counts a player's report of someone else's upload. It does nothing if they reported it before or it is gone.
function Showcase.report(player: Player, owner: number, slot: number, id: string)
	if owner == player.UserId then
		return
	end
	local hidden: boolean = false
	update(owner, function(person)
		local upload = Archive.live(person.uploads, slot, id)
		local counted = upload ~= nil and Archive.report(upload, player.UserId)
		hidden = counted and upload ~= nil and Archive.isHidden(upload)
		return if counted then person else nil
	end)
	if hidden then
		sortSlot(owner, slot)
		table.clear(lists)
	end
end

-- Shows a hidden upload again and forgets its reports. Nothing in the game calls this: a developer who reviewed the
-- upload runs it on a server, with the ID of that upload. A newer one in the same slot stays as it is.
function Showcase.restore(owner: number, slot: number, id: string)
	update(owner, function(person)
		local upload = Archive.live(person.uploads, slot, id)
		if not upload then
			return nil
		end
		upload.reporters = nil
		return person
	end)
	sortSlot(owner, slot)
	table.clear(lists)
end

-- Adds a fight's score to this week's board, and keeps the build that earned it.
function Showcase.record(player: Player, score: number, build: BuildRules.Build)
	-- The made-up players of a Studio test have negative IDs, and stay off the real board.
	if player.UserId <= 0 then
		return
	end
	local week, endedAt = Archive.week(os.time()), os.clock()
	local total: unknown = DataStoreService:GetOrderedDataStore(`Board_{week}`)
		:IncrementAsync(tostring(player.UserId), score)
	-- The answer is their score now, so the board doesn't have to read it again.
	if type(total) == "number" then
		scores[player.UserId] = { time = os.clock(), week = week, value = total }
	end
	local function note()
		update(player.UserId, function(person)
			if WeeklyRewards.replacesBuild(person.week, week, os.clock() - endedAt) then
				person.shown, person.week = build, week
			end
			person.weeks = WeeklyRewards.addWeek(person.weeks, week)
			return person
		end)
	end
	-- The score is in already, so only this is tried again. Without it, a player who stays away for long isn't paid.
	local ok, problem = pcall(note)
	for _, seconds in REPAIR_AFTER do
		if ok then
			return
		end
		task.wait(seconds)
		ok, problem = pcall(note)
	end
	if not ok then
		error(problem, 0)
	end
end

-- The latest leaderboard weeks a player scored in.
function Showcase.scoredWeeks(owner: number): { number }
	return personOf(owner).weeks
end

-- A player's place on the board of one week, or nothing if they aren't on it.
function Showcase.placeIn(week: number, owner: number): number?
	local page = top(`Board_{week}`, DataStoreService:GetOrderedDataStore(`Board_{week}`))
	for place, item in each(page) do
		if item.key == tostring(owner) then
			return place
		end
	end
	return nil
end

-- The line about the viewer under this week's board, from the rows it shows. Their own score is only read if they
-- aren't in one of them, and then only every few minutes.
function Showcase.ownLine(viewer: number, rows: { Row }): string
	for _, row in rows do
		if row.owner == viewer then
			return Archive.ownLine(row.rank, row.score, nil)
		end
	end
	local week = Archive.week(os.time())
	local cached = scores[viewer]
	if not cached or cached.week ~= week or os.clock() - cached.time >= KEEP_FOR then
		local value: unknown = DataStoreService:GetOrderedDataStore(`Board_{week}`):GetAsync(tostring(viewer))
		cached = { time = os.clock(), week = week, value = if type(value) == "number" then value else 0 }
		scores[viewer] = cached
	end
	local last = rows[Archive.BOARD_SIZE]
	return Archive.ownLine(nil, cached.value, last and last.score)
end

-- This week's top players, with the build each one last scored with. `viewer` is who looks at their uploads.
function Showcase.board(viewer: number): { Row }
	local week = Archive.week(os.time())
	local page = top(`Board_{week}`, DataStoreService:GetOrderedDataStore(`Board_{week}`))
	local rows: { Row } = {}
	for rank, item in each(page) do
		local owner = tonumber(item.key)
		if not owner then
			continue
		end
		local person = personOf(owner)
		local shown = if person.week == week then person.shown else nil
		local archived: number?, id: string? = nil, nil
		local visible = 0
		for _, upload in person.uploads do
			if Archive.isHidden(upload) or not Archive.canSee(upload, owner, viewer) then
				continue
			end
			visible += 1
			if shown and Archive.same(upload.build, shown) then
				archived, id = upload.slot, upload.id
			end
		end
		table.insert(rows, {
			rank = rank,
			owner = owner,
			ownerName = nameOf(owner),
			score = item.value,
			build = shown,
			archived = archived,
			id = id,
			uploads = visible,
		})
	end
	return rows
end

return Showcase

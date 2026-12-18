--!strict
-- The build archive and the weekly leaderboard, shared by every server through data stores.
-- Each player has one record: their uploads, and the build that last earned them leaderboard score.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")
local Archive = require(ReplicatedStorage.Shared.Archive)
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)

local Showcase = {}

-- What the tablet shows for one archive upload.
export type Entry = {
	owner: number,
	ownerName: string,
	slot: number,
	name: string,
	build: BuildRules.Build,
	copies: number,
}
-- What the tablet shows for one leaderboard row. `archived` is the slot of the same build in the archive.
export type Row = {
	rank: number,
	owner: number,
	ownerName: string,
	score: number,
	build: BuildRules.Build?,
	archived: number?,
	uploads: number,
}
export type Sort = "copies" | "newest"
type Person = { uploads: { Archive.Upload }, shown: BuildRules.Build?, week: number? }

-- Lists and records are read again after this many seconds, to stay inside Roblox's data store limits.
local KEEP_FOR = 300

local stores: {
	people: DataStore,
	copies: OrderedDataStore,
	newest: OrderedDataStore,
}? = nil
local people: { [number]: { time: number, person: Person } } = {}
local names: { [number]: string } = {}
local lists: { [string]: { time: number, value: { unknown } } } = {}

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
		return { uploads = {}, shown = nil, week = nil }
	end
	local data = raw :: { [string]: unknown }
	local week = if type(data.week) == "number" then data.week else nil
	return { uploads = Archive.readUploads(data.uploads), shown = BuildRules.read(data.shown), week = week }
end

local function remember(owner: number, person: Person)
	people[owner] = { time = os.clock(), person = person }
end

-- Throws if the data store can't be reached. Callers wrap it in pcall.
local function personOf(owner: number): Person
	local cached = people[owner]
	if cached and os.clock() - cached.time < KEEP_FOR then
		return cached.person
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
		return { uploads = person.uploads, shown = person.shown, week = person.week }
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

function Showcase.uploads(owner: number): { Entry }
	local entries: { Entry } = {}
	for _, upload in personOf(owner).uploads do
		table.insert(entries, {
			owner = owner,
			ownerName = nameOf(owner),
			slot = upload.slot,
			name = upload.name,
			build = upload.build,
			copies = upload.copies,
		})
	end
	return entries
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
	local isNew = true
	update(player.UserId, function(person)
		local earlier = Archive.existing(person.uploads, name, build)
		isNew = earlier == nil
		if earlier then
			slot = earlier.slot
			return person
		end
		slot = Archive.freeSlot(person.uploads)
		if not slot then
			problem = `You already have {Archive.MAX_UPLOADS} uploads. Remove one first.`
			return nil
		end
		table.insert(person.uploads, { slot = slot, name = name, build = build, copies = 0 })
		return person
	end)
	if slot and not problem then
		local key = entryKey(player.UserId, slot)
		local s = reach()
		table.clear(lists)
		if isNew then
			s.copies:SetAsync(key, 0)
			s.newest:SetAsync(key, os.time())
		else
			-- Only fills in what an earlier try missed, so uploading again never moves a build up.
			if not s.copies:GetAsync(key) then
				s.copies:SetAsync(key, 0)
			end
			if not s.newest:GetAsync(key) then
				s.newest:SetAsync(key, os.time())
			end
		end
	end
	return problem
end

function Showcase.remove(player: Player, slot: number)
	update(player.UserId, function(person)
		for at, upload in person.uploads do
			if upload.slot == slot then
				table.remove(person.uploads, at)
				return person
			end
		end
		return nil
	end)
	local key = entryKey(player.UserId, slot)
	local s = reach()
	table.clear(lists)
	s.copies:RemoveAsync(key)
	s.newest:RemoveAsync(key)
end

-- The most copied or newest uploads.
function Showcase.browse(sort: Sort): { Entry }
	local s = reach()
	local page = top(sort, if sort == "copies" then s.copies else s.newest)
	local entries: { Entry } = {}
	for _, item in each(page) do
		local owner, slot = string.match(item.key, "^(%d+)_(%d+)$")
		local ownerId, slotNumber = tonumber(owner), tonumber(slot)
		local upload = if ownerId and slotNumber then slotOf(personOf(ownerId), slotNumber) else nil
		if ownerId and upload then
			table.insert(entries, {
				owner = ownerId,
				ownerName = nameOf(ownerId),
				slot = upload.slot,
				name = upload.name,
				build = upload.build,
				copies = upload.copies,
			})
		end
	end
	return entries
end

-- How often an upload was copied, as stored right now. Nothing if it is gone.
local function countNow(owner: number, slot: number): number?
	local count: number? = nil
	update(owner, function(person)
		local upload = slotOf(person, slot)
		count = upload and upload.copies
		return nil
	end)
	return count
end

-- Gives back an uploaded build to copy, and counts the copy unless it is the player's own.
-- `seen` is the build the player picked. Returns nothing if it was removed or replaced since.
function Showcase.copy(player: Player, owner: number, slot: number, seen: BuildRules.Build): BuildRules.Build?
	local found: BuildRules.Build? = nil
	update(owner, function(person)
		local stored = Archive.live(person.uploads, slot, seen)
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
		-- The copy itself worked, so a failed count only leaves the sorting behind until the next copy.
		local ok, problem = pcall(function()
			local key, s = entryKey(owner, slot), reach()
			Archive.settle(function()
				return countNow(owner, slot)
			end, function(count)
				if count then
					s.copies:SetAsync(key, count)
				else
					s.copies:RemoveAsync(key)
				end
			end)
		end)
		if not ok then
			warn(`Sorting the copies of {owner}'s slot {slot} failed: {problem}`)
		end
	end
	return found
end

-- Adds a fight's score to this week's board, and keeps the build that earned it.
function Showcase.record(player: Player, score: number, build: BuildRules.Build)
	local week = Archive.week(os.time())
	DataStoreService:GetOrderedDataStore(`Board_{week}`):IncrementAsync(tostring(player.UserId), score)
	update(player.UserId, function(person)
		person.shown, person.week = build, week
		return person
	end)
end

-- This week's top players, with the build each one last scored with.
function Showcase.board(): { Row }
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
		local archived: number? = nil
		for _, upload in person.uploads do
			if shown and Archive.same(upload.build, shown) then
				archived = upload.slot
			end
		end
		table.insert(rows, {
			rank = rank,
			owner = owner,
			ownerName = nameOf(owner),
			score = item.value,
			build = shown,
			archived = archived,
			uploads = #person.uploads,
		})
	end
	return rows
end

return Showcase

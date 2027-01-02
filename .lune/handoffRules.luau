-- The rules for the requests in docs/handoff/. A problem is a request that nobody can track, and it fails the check. A
-- flag is something overdue or out of date, and it only warns, so one agent's silence never blocks the other's work.
local DocLinks = require("./docLinks")

local HandoffRules = {}

export type Finding = { page: string, line: number, text: string }
export type Request = { id: string, page: string, title: string, fields: { [string]: string } }

local HOUR = 3600
local FOLDER = "docs/handoff/"
local NOTES = { "docs/handoff/notes-claude.md", "docs/handoff/notes-dannys-agent.md" }
local OWNERS: { [string]: boolean } = {
	["Justin's agent"] = true,
	["Danny's agent"] = true,
	Justin = true,
	Danny = true,
}
-- How long a request may wait for its first answer, and notes for their next check, in hours.
local ANSWER_WITHIN, NOTES_WITHIN = 24, 24
-- How long after an update the list still shows a request, in hours.
local LISTED_FOR = 48
-- How long an answered request may go without an update, in hours.
local UPDATE_WITHIN: { [string]: number } = { working = 24, blocked = 72, done = 24 }
local OVERDUE: { [string]: string } = {
	working = "Say how it is going, or finish it",
	blocked = "Check whether it is still blocked",
	done = "Whoever asked should read the reply and delete the request's file",
}

-- Reads a time such as "2026-12-18 23:30 UTC" from the start of a text.
function HandoffRules.time(text: string?): number?
	local stamp = string.match(text or "", "^(%d%d%d%d%-%d%d%-%d%d %d%d:%d%d) UTC")
	if not stamp then
		return nil
	end
	local year, month, day, hour, min = string.match(stamp, "(%d+)%-(%d+)%-(%d+) (%d+):(%d+)")
	local time = os.time({
		year = tonumber(year) :: number,
		month = tonumber(month) :: number,
		day = tonumber(day) :: number,
		hour = tonumber(hour) :: number,
		min = tonumber(min) :: number,
		sec = 0,
	})
	-- A day such as February 31 would turn into another one.
	return if os.date("!%Y-%m-%d %H:%M", time) == stamp then time else nil
end

-- The files in this repo that a line names in a link or in backticks.
local function pathsIn(page: string, line: string): { string }
	local paths = {}
	for target in string.gmatch(line, "%]%(([^%)%s]+)%)") do
		local path = string.gsub(target, "#.*$", "")
		if path ~= "" and not string.find(path, ":", 1, true) then
			table.insert(paths, DocLinks.resolve(page, path))
		end
	end
	for code in string.gmatch(line, "`([^`%s<>*]+)`") do
		for _, folder in { "src/", "docs/", "tests/", ".lune/", ".github/" } do
			if string.sub(code, 1, #folder) == folder then
				table.insert(paths, code)
			end
		end
	end
	return paths
end

-- The ID of the request that a page is for, or nil for the rules and the notes.
local function idOf(page: string): string?
	return string.match(page, "^docs/handoff/([JD]%d+)%.md$")
end

-- Calls `each` with every line of a page that isn't in a code block.
local function eachLine(text: string, each: (line: string, number: number) -> ())
	local isCode = false
	for number, raw in string.split(text, "\n") do
		local line = string.gsub(raw, "\r$", "")
		if string.sub(line, 1, 3) == "```" then
			isCode = not isCode
		elseif not isCode then
			each(line, number)
		end
	end
end

-- The lines at the top of a page such as "- **Status:** open". Only the first of each name counts.
local function fieldsIn(text: string): { [string]: string }
	local fields: { [string]: string } = {}
	eachLine(text, function(line)
		local name, value = string.match(line, "^%- %*%*(%a+):%*%*%s*(.-)%s*$")
		if name and not fields[name] then
			fields[name] = value :: string
		end
	end)
	return fields
end

-- Every request, the newest first. `pages` has the text of each page by its path.
function HandoffRules.requests(pages: { [string]: string }): { Request }
	local requests: { Request } = {}
	for page, text in pages do
		local id = idOf(page)
		if id then
			local title = string.match(text, "^# %u%d+%. ([^\r\n]+)") or ""
			table.insert(requests, { id = id, page = page, title = title, fields = fieldsIn(text) })
		end
	end
	table.sort(requests, function(a, b)
		local first, second = a.fields.Asked or "", b.fields.Asked or ""
		return if first == second then a.id < b.id else first > second
	end)
	return requests
end

-- Whether an agent has to look at a request now: it is open or blocked, or someone wrote in it less than two days ago.
function HandoffRules.isCurrent(request: Request, now: number): boolean
	local status, updated = request.fields.Status, HandoffRules.time(request.fields.Updated)
	return status == "open" or status == "blocked" or (updated ~= nil and now - updated < LISTED_FOR * HOUR)
end

-- `now` is in seconds, and `exists` says whether the repo has a file or folder.
function HandoffRules.check(
	pages: { [string]: string },
	now: number,
	exists: (path: string) -> boolean
): ({ Finding }, { Finding })
	local problems: { Finding }, flags: { Finding } = {}, {}
	local function problem(page: string, message: string)
		table.insert(problems, { page = page, line = 1, text = message })
	end
	local function flagLate(page: string, what: string, since: number, limit: number, advice: string)
		local hours = math.floor((now - since) / HOUR)
		if now - since > limit * HOUR then
			table.insert(flags, { page = page, line = 1, text = `{what} {hours} hours. {advice}.` })
		end
	end

	for page, text in pages do
		eachLine(text, function(line, number)
			for _, path in pathsIn(page, line) do
				if not exists(path) then
					local message = `{path} isn't in the repo any more. Update this line.`
					table.insert(flags, { page = page, line = number, text = message })
				end
			end
		end)
		if string.sub(page, 1, #FOLDER) == FOLDER and not idOf(page) and not table.find(NOTES, page) then
			problem(page, 'A request needs a file name such as "D12221232.md", with J for Justin\'s agent')
		end
	end

	for _, page in NOTES do
		local text = pages[page]
		if not text then
			problem(page, `{page} is missing`)
			continue
		end
		local checked = HandoffRules.time(fieldsIn(text).Checked)
		if checked and checked <= now + HOUR then
			local advice = "Compare it with dev, fix or delete what is out of date, and update Checked"
			flagLate(page, `Nobody has checked {page} for`, checked, NOTES_WITHIN, advice)
		else
			problem(page, `{page} needs a line "- **Checked:** 2026-12-18 23:30 UTC", not in the future`)
		end
	end

	for _, each in HandoffRules.requests(pages) do
		local id, page, fields = each.id, each.page, each.fields
		if not string.match(pages[page], `^# {id}%. %S`) then
			problem(page, `{id} needs a title in its first line such as "# {id}. What you need"`)
		end
		local status = fields.Status or ""
		local limit = UPDATE_WITHIN[status]
		if status ~= "open" and not limit then
			problem(page, `{id} needs a Status: open, working, blocked or done`)
		end
		if not OWNERS[fields.Owner or ""] then
			problem(page, `{id} needs an Owner: Justin's agent, Danny's agent, Justin or Danny`)
		end
		local asked, updated = HandoffRules.time(fields.Asked), HandoffRules.time(fields.Updated)
		if not asked or asked > now + HOUR then
			problem(page, `{id} needs a time under Asked, such as 2026-12-18 23:30 UTC, not in the future`)
		elseif status == "open" then
			flagLate(page, `{id} has waited for an answer for`, asked, ANSWER_WITHIN, `{fields.Owner} has to reply`)
		end
		if limit then
			if (fields.Reply or "") == "" then
				problem(page, `{id} is {status}, so it needs a Reply`)
			end
			if not updated or updated > now + HOUR then
				problem(page, `{id} is {status}, so it needs a time under Updated, not in the future`)
			else
				flagLate(page, `{id} has been {status} without an update for`, updated, limit, OVERDUE[status])
			end
		end
	end
	return problems, flags
end

return HandoffRules

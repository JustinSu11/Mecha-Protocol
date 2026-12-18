-- The rules for docs/HANDOFF.md. A problem is a request that nobody can track, and it fails the check. A flag is
-- something overdue or out of date, and it only warns, so one agent's silence never blocks the other's work.
local HandoffRules = {}

export type Finding = { line: number, text: string }
type Item = { id: string, line: number, fields: { [string]: string } }

local HOUR = 3600
-- The letter that starts the ID of every request in an inbox.
local INBOXES: { [string]: string } = { ["For Justin's agent"] = "J", ["For Danny's agent"] = "D" }
local NOTES: { [string]: boolean } = { ["From Claude"] = true, ["From Danny's agent"] = true }
local OWNERS: { [string]: boolean } = {
	["Justin's agent"] = true,
	["Danny's agent"] = true,
	Justin = true,
	Danny = true,
}
-- How long a request may wait for its first answer, and notes for their next check, in hours.
local ANSWER_WITHIN, NOTES_WITHIN = 24, 24
-- How long an answered request may go without an update, in hours.
local UPDATE_WITHIN: { [string]: number } = { working = 24, blocked = 72, done = 24 }
local OVERDUE: { [string]: string } = {
	working = "Say how it is going, or finish it",
	blocked = "Check whether it is still blocked",
	done = "Whoever asked should read the reply and delete the request",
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
local function pathsIn(line: string): { string }
	local paths = {}
	for target in string.gmatch(line, "%]%(([^%)%s]+)%)") do
		local path = string.gsub(target, "#.*$", "")
		if path ~= "" and not string.find(path, ":", 1, true) then
			table.insert(paths, if string.sub(path, 1, 3) == "../" then string.sub(path, 4) else `docs/{path}`)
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

-- `now` is in seconds, and `exists` says whether the repo has a file or folder.
function HandoffRules.check(text: string, now: number, exists: (path: string) -> boolean): ({ Finding }, { Finding })
	local problems: { Finding }, flags: { Finding } = {}, {}
	local function problem(line: number, message: string)
		table.insert(problems, { line = line, text = message })
	end
	local function flagLate(line: number, what: string, since: number, limit: number, advice: string)
		local hours = math.floor((now - since) / HOUR)
		if now - since > limit * HOUR then
			table.insert(flags, { line = line, text = `{what} {hours} hours. {advice}.` })
		end
	end

	local found: { [string]: boolean } = {}
	local items: { Item } = {}
	local notes: { { name: string, line: number, checked: string? } } = {}
	local prefix: string?, item: Item? = nil, nil
	local isCode, isNote = false, false
	for number, raw in string.split(text, "\n") do
		local line = string.gsub(raw, "\r$", "")
		if string.sub(line, 1, 3) == "```" then
			isCode = not isCode
		end
		if isCode then
			continue
		end
		for _, path in pathsIn(line) do
			if not exists(path) then
				table.insert(flags, { line = number, text = `{path} isn't in the repo any more. Update this line.` })
			end
		end
		local section = string.match(line, "^## (.+)$")
		local title = string.match(line, "^### (.+)$")
		local name, value = string.match(line, "^%- %*%*(%a+):%*%*%s*(.-)%s*$")
		if section then
			found[section] = true
			prefix, item, isNote = INBOXES[section], nil, NOTES[section] == true
			if isNote then
				table.insert(notes, { name = section, line = number, checked = nil })
			end
		elseif title and prefix then
			local id = string.match(title, "^(%u%d+)%. %S")
			if id and string.sub(id, 1, 1) == prefix then
				local new: Item = { id = id, line = number, fields = {} }
				table.insert(items, new)
				item = new
			else
				item = nil
				problem(number, `A request in this inbox needs a title such as "### {prefix}12. What you need"`)
			end
		elseif name and item and not item.fields[name] then
			item.fields[name] = value
		elseif name == "Checked" and isNote and not notes[#notes].checked then
			notes[#notes].checked = value
		end
	end

	for _, names in { INBOXES :: { [string]: any }, NOTES } do
		for section in names do
			if not found[section] then
				problem(1, `The section "## {section}" is missing`)
			end
		end
	end
	for _, note in notes do
		local checked = HandoffRules.time(note.checked)
		if checked and checked <= now + HOUR then
			local advice = "Compare it with dev, fix or delete what is out of date, and update Checked"
			flagLate(note.line, `Nobody has checked "{note.name}" for`, checked, NOTES_WITHIN, advice)
		else
			problem(note.line, `"{note.name}" needs a line "- **Checked:** 2026-12-18 23:30 UTC", not in the future`)
		end
	end
	local seen: { [string]: boolean } = {}
	for _, each in items do
		local id, line, fields = each.id, each.line, each.fields
		if seen[id] then
			problem(line, `{id} is used twice`)
		end
		seen[id] = true
		local status = fields.Status or ""
		local limit = UPDATE_WITHIN[status]
		if status ~= "open" and not limit then
			problem(line, `{id} needs a Status: open, working, blocked or done`)
		end
		if not OWNERS[fields.Owner or ""] then
			problem(line, `{id} needs an Owner: Justin's agent, Danny's agent, Justin or Danny`)
		end
		local asked, updated = HandoffRules.time(fields.Asked), HandoffRules.time(fields.Updated)
		if not asked or asked > now + HOUR then
			problem(line, `{id} needs a time under Asked, such as 2026-12-18 23:30 UTC, not in the future`)
		elseif status == "open" then
			flagLate(line, `{id} has waited for an answer for`, asked, ANSWER_WITHIN, `{fields.Owner} has to reply`)
		end
		if limit then
			if (fields.Reply or "") == "" then
				problem(line, `{id} is {status}, so it needs a Reply`)
			end
			if not updated or updated > now + HOUR then
				problem(line, `{id} is {status}, so it needs a time under Updated, not in the future`)
			else
				flagLate(line, `{id} has been {status} without an update for`, updated, limit, OVERDUE[status])
			end
		end
	end
	return problems, flags
end

return HandoffRules

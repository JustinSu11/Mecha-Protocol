-- Every lesson in docs/LESSONS.md can be used: it says what was meant, what to do, and what catches it next time.
local fs = require("@lune/fs")

local FIELDS = { "Meant", "Sure", "Do", "From", "Check", "Repeats" }

type Lesson = { title: string, fields: { [string]: string } }

local function read(text: string): { Lesson }
	local lessons: { Lesson } = {}
	for _, raw in string.split(text, "\n") do
		local line = string.gsub(raw, "\r$", "")
		local title = string.match(line, "^### (.+)$")
		local name, value = string.match(line, "^%- %*%*(%a+):%*%*%s*(.-)%s*$")
		if title then
			table.insert(lessons, { title = title, fields = {} })
		elseif name and #lessons > 0 then
			lessons[#lessons].fields[name] = value
		end
	end
	return lessons
end

-- Returns what is wrong with the lessons.
local function check(lessons: { Lesson }): { string }
	local problems: { string } = {}
	local seen: { [string]: boolean } = {}
	for _, lesson in lessons do
		local title, fields = lesson.title, lesson.fields
		local id = string.match(title, "^(L%d+)%. %S")
		if not id or seen[id] then
			table.insert(problems, `"{title}" needs a number of its own, such as "L7. What it is about"`)
		else
			seen[id] = true
		end
		for _, name in FIELDS do
			if (fields[name] or "") == "" then
				table.insert(problems, `"{title}" has no {name}`)
			end
		end
		local sure, from, how = fields.Sure or "", fields.From or "", fields.Check or ""
		if sure ~= "yes" and sure ~= "my reading" then
			table.insert(problems, `"{title}" has to say "yes" or "my reading" under Sure`)
		end
		if not string.match(from, "^%a+, %d%d%d%d%-%d%d%-%d%d$") then
			table.insert(problems, `"{title}" needs a name and a date under From`)
		end
		local test = string.match(how, "^`(tests/[%w]+%.luau)`$")
		if not string.match(how, "^by eye: %S") and not (test and fs.isFile(test)) then
			table.insert(problems, `"{title}" needs a test that exists under Check, or "by eye:" and who looks at what`)
		end
		if not string.match(fields.Repeats or "", "^%d+$") then
			table.insert(problems, `"{title}" needs a number under Repeats`)
		end
	end
	return problems
end

local lessons = read(fs.readFile("docs/LESSONS.md"))
local problems = check(lessons)
assert(#lessons > 0 and #problems == 0, table.concat(problems, "\n"))

-- The check itself finds a lesson nobody could use. Each change breaks one thing.
local function broken(changes: { [string]: string }): number
	local fields = {
		Meant = "A point.",
		Sure = "yes",
		Do = "Something.",
		From = "Justin, 2026-12-19",
		Check = "`tests/lessons.luau`",
		Repeats = "0",
	}
	for name, value in changes do
		fields[name] = value
	end
	return #check({ { title = "L1. A title", fields = fields } })
end
assert(broken({}) == 0 and broken({ Check = "by eye: Claude looks at the sheet." }) == 0)
assert(broken({ Check = "`tests/gone.luau`" }) == 1 and broken({ Check = "by eye" }) == 1)
assert(broken({ Sure = "maybe" }) == 1 and broken({ From = "Justin" }) == 1 and broken({ Repeats = "often" }) == 1)
assert(broken({ Meant = "" }) == 1)
assert(#check({ lessons[1], lessons[1] }) == 1, "Two lessons had the same number")
print(`ok: {#lessons} lessons that say what was meant and what catches it next time`)

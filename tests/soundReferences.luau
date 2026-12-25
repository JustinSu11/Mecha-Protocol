-- Every new sound is built from real references: sounds/game/REFERENCES.md names at least three for it.
-- Justin, 2026-12-25: "search for references for the sounds that its making. I can tell its not doing that".
local fs = require("@lune/fs")

-- The files up to version d came before this rule.
local FIRST_VERSION = "e"

-- The sections of the page by the name of the sound.
local function read(page: string): { [string]: string }
	local sections: { [string]: string } = {}
	local current: string? = nil
	for _, line in string.split(page, "\n") do
		local heading = string.match(line, "^#+%s+(.-)%s*$")
		if heading then
			current = heading
			sections[heading] = ""
		elseif current then
			sections[current] ..= line .. "\n"
		end
	end
	return sections
end

-- The sounds among these files that need a section.
local function newSounds(files: { string }): { string }
	local names: { string } = {}
	for _, file in files do
		local name, version = string.match(file, "^(%w+)%-(%l)[%-%d]*%.ogg$")
		-- The crate film has its references in its own request.
		if name and version and version >= FIRST_VERSION and not string.match(name, "^CrateFilm") then
			if not table.find(names, name) then
				table.insert(names, name)
			end
		end
	end
	return names
end

-- Returns what is missing in the section of a sound.
local function problems(section: string?): { string }
	if not section then
		return { "has no section" }
	end
	local found: { string } = {}
	local links: { string } = {}
	local checked = false
	for _, line in string.split(section, "\n") do
		local how, link = string.match(line, "^%- %*%*Reference:%*%* (%a+), %[.-%]%((https?://[^%s%)]+)%)")
		if how and link then
			-- Another second of the same video isn't another reference.
			local place = string.gsub(link, "[&?]t=%d+s?$", "")
			if not table.find(links, place) then
				table.insert(links, place)
			end
			checked = checked or how == "measured" or how == "heard"
		end
	end
	if #links < 3 then
		table.insert(found, `names {#links} of at least 3 references`)
	end
	if not checked then
		table.insert(found, "has no reference that was measured or heard")
	end
	for _, field in { "Idea", "Prompt", "Ours" } do
		if not string.match(section, `%- %*%*{field}:%*%* %S`) then
			table.insert(found, `has no {field}`)
		end
	end
	return found
end

local sections = read(fs.readFile("sounds/game/REFERENCES.md"))
local missing: { string } = {}
for _, name in newSounds(fs.readDir("sounds/game")) do
	for _, problem in problems(sections[name]) do
		table.insert(missing, `{name} {problem} in sounds/game/REFERENCES.md`)
	end
end
assert(#missing == 0, table.concat(missing, "\n"))

-- The check itself sees which files are new.
local new =
	newSounds({ "Hit-e-1.ogg", "Hit-e-2.ogg", "CrateOpen1-f.ogg", "Kill-d.ogg", "CrateFilmRailgun-e.ogg", "AGAIN.md" })
assert(#new == 2 and new[1] == "Hit" and new[2] == "CrateOpen1")

-- And it finds a section that only looks like research.
local function page(references: { string }, rest: string?): string
	local lines = { "### Hit" }
	for _, reference in references do
		table.insert(lines, `- **Reference:** {reference}: a deep knock`)
	end
	table.insert(lines, rest or "- **Idea:** a\n- **Prompt:** b\n- **Ours:** c")
	return table.concat(lines, "\n")
end
local ONE = "measured, [One](https://a.example/watch?v=1&t=8s), 0:08"
local TWO = "read, [Two](https://b.example/2)"
local THREE = "heard, [Three](https://c.example/3), 1:05"
local function count(text: string): number
	return #problems(read(text).Hit)
end
assert(count(page({ ONE, TWO, THREE })) == 0)
assert(#problems(nil) == 1 and count(page({ ONE, TWO })) == 1)
assert(count(page({ ONE, "measured, [One](https://a.example/watch?v=1&t=20s), 0:20", TWO })) == 1)
assert(count(page({ TWO, "read, [Four](https://d.example/4)", "read, [Five](https://e.example/5)" })) == 1)
assert(count(page({ "a game", "another game", "a film" })) == 2)
assert(count(page({ ONE, TWO, THREE }, "- **Idea:** a\n- **Prompt:**")) == 2)

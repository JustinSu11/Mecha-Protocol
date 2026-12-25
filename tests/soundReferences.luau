-- Every new sound is built on a real reference that sounds/game/REFERENCES.md names.
-- Justin, 2026-12-25: "search for references for the sounds that its making. I can tell its not doing that".
-- Later that day: "pick one reference and have it critiqued by a subagent and reiterate on the sound until it passes.
-- Tell it to use the new sound generator, tell the critique to not accept sounds built from code".
local fs = require("@lune/fs")

-- The files up to version d came before the references.
local FIRST_VERSION = "e"
-- The files up to version f came before the generator and the critic.
local FIRST_JUDGED = "g"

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

-- The sounds among these files that need a section, each with its newest version.
local function newSounds(files: { string }): { [string]: string }
	local newest: { [string]: string } = {}
	for _, file in files do
		local name, version = string.match(file, "^(%w+)%-(%l)[%-%d]*%.ogg$")
		-- The crate film has its references in its own request.
		if name and version and version >= FIRST_VERSION and not string.match(name, "^CrateFilm") then
			if version > (newest[name] or "") then
				newest[name] = version
			end
		end
	end
	return newest
end

-- Returns what is missing in the section of a sound.
local function problems(section: string?, version: string): { string }
	if not section then
		return { "has no section" }
	end
	local found: { string } = {}
	local measured: { [string]: boolean } = {}
	local checked = false
	for _, line in string.split(section, "\n") do
		local how, link = string.match(line, "^%- %*%*Reference:%*%* (%a+), %[.-%]%((https?://[^%s%)]+)%)")
		if how and link then
			measured[link] = measured[link] or how == "measured"
			checked = checked or how == "measured" or how == "heard"
		end
	end
	if not checked then
		table.insert(found, "has no reference that was measured or heard")
	end
	for _, field in { "Idea", "Prompt", "Ours" } do
		if not string.match(section, `%- %*%*{field}:%*%* %S`) then
			table.insert(found, `has no {field}`)
		end
	end
	if version < FIRST_JUDGED then
		return found
	end
	local builtOn: { string } = {}
	for link in string.gmatch(section, "%- %*%*Built on:%*%* %[[^\n]-%]%((https?://[^%s%)]+)%)") do
		table.insert(builtOn, link)
	end
	if #builtOn ~= 1 then
		table.insert(found, `is built on {#builtOn} references instead of one`)
	elseif not measured[builtOn[1]] then
		table.insert(found, "is built on a reference that has no measured line")
	end
	if not string.match(section, "%- %*%*Made with:%*%* [^\n]*sound generator") then
		table.insert(found, "doesn't say that the sound generator made it")
	end
	if not string.match(section, "%- %*%*Critic:%*%* passed") then
		table.insert(found, "was not passed by a critic")
	end
	return found
end

local sections = read(fs.readFile("sounds/game/REFERENCES.md"))
local missing: { string } = {}
for name, version in newSounds(fs.readDir("sounds/game")) do
	for _, problem in problems(sections[name], version) do
		table.insert(missing, `{name} {problem} in sounds/game/REFERENCES.md`)
	end
end
assert(#missing == 0, table.concat(missing, "\n"))

-- The check itself sees which files are new.
local new = newSounds({
	"Hit-e-1.ogg",
	"Hit-g-2.ogg",
	"Hit-f-1.ogg",
	"CrateOpen1-f.ogg",
	"Kill-d.ogg",
	"CrateFilmRailgun-e.ogg",
	"AGAIN.md",
})
assert(new.Hit == "g" and new.CrateOpen1 == "f" and not new.Kill and not new.CrateFilmRailgun and not new.AGAIN)

-- And it finds a section that only looks like research.
local ONE = "- **Reference:** measured, [One](https://a.example/watch?v=1), 0:08: a deep knock"
local TWO = "- **Reference:** read, [Two](https://b.example/2): somebody describes it"
local WORDS = "- **Idea:** a\n- **Prompt:** b\n- **Ours:** c"
local ON_ONE = "- **Built on:** [One](https://a.example/watch?v=1), because Justin named it"
local ON_TWO = "- **Built on:** [Two](https://b.example/2)"
local MADE = "- **Made with:** Codex's sound generator, then cut to 0.9 s"
local PASSED = "- **Critic:** passed on try 3"
local function count(version: string, lines: { string }): number
	return #problems(read("### Hit\n" .. table.concat(lines, "\n")).Hit, version)
end
assert(#problems(nil, "e") == 1)
assert(count("f", { ONE, WORDS }) == 0 and count("f", { TWO, WORDS }) == 1 and count("f", { "a game", WORDS }) == 1)
assert(count("f", { ONE, "- **Idea:** a\n- **Prompt:**" }) == 2)
assert(count("g", { ONE, TWO, WORDS, ON_ONE, MADE, PASSED }) == 0)
assert(count("g", { ONE, WORDS }) == 3)
assert(count("g", { ONE, TWO, WORDS, ON_TWO, MADE, PASSED }) == 1)
assert(count("g", { ONE, TWO, WORDS, ON_ONE, ON_TWO, MADE, PASSED }) == 1)
assert(count("g", { ONE, WORDS, ON_ONE, "- **Made with:** a script with noise and filters", PASSED }) == 1)
assert(count("g", { ONE, WORDS, ON_ONE, MADE, "- **Critic:** failed on try 3" }) == 1)

-- Every link between our pages leads somewhere, and the index of the design doc lists every one of its pages. Justin asked
-- for this on 2027-01-01, when the design doc was split, so that no page is forgotten or goes stale.
local fs = require("@lune/fs")

local DesignDoc = require("../.lune/designDoc")
local DocLinks = require("../.lune/docLinks")

-- The check itself finds each kind of broken link, and nothing else.
assert(DocLinks.slug("Who's first? `Solo` & Duo") == "whos-first-solo--duo")
local found = DocLinks.broken({
	["docs/A.md"] = table.concat({
		"# A page",
		"## Twice",
		"## Twice",
		'<a id="mark"></a>',
		"[ok](#a-page) [ok](#twice-1) [ok](#mark) [ok](sub/B.md) [ok](sub/B.md#part) [ok](https://a.b/c.md#d) [ok](gone.jpg)",
		"`[code](gone.md)`",
		"```",
		"[code](gone.md)",
		"```",
		"[bad](#nothing) [bad](gone.md)",
	}, "\n"),
	["docs/sub/B.md"] = "## Part\n[ok](../A.md#twice) [bad](../A.md#part)",
})
local links = {}
for _, each in found do
	table.insert(links, `{each.page}:{each.line} {each.link}`)
end
local wanted = "docs/A.md:10 #nothing, docs/A.md:10 gone.md, docs/sub/B.md:2 ../A.md#part"
assert(table.concat(links, ", ") == wanted, table.concat(links, ", "))

-- Our own pages. The archive stays as it was written, and the skills are copies of Justin's.
local SKIP: { [string]: boolean } = { ["docs/HANDOFF-ARCHIVE.md"] = true }
local pages: { [string]: string } = {}
local function read(folder: string)
	for _, name in fs.readDir(folder) do
		local path = `{folder}/{name}`
		if fs.isDir(path) then
			read(path)
		elseif string.match(name, "%.md$") and not SKIP[path] then
			pages[path] = fs.readFile(path)
		end
	end
end
for _, folder in { "docs", "models", "sounds", "effects" } do
	read(folder)
end
for _, name in { "AGENTS.md", "README.md" } do
	pages[name] = fs.readFile(name)
end
-- A link to the archive is fine, also without looking inside.
pages["docs/HANDOFF-ARCHIVE.md"] = ""

local problems = {}
for _, each in DocLinks.broken(pages) do
	table.insert(problems, `{each.page}:{each.line} links to {each.link}, which doesn't exist`)
end

local listed: { [string]: boolean } = {}
for _, name in DesignDoc.pages() do
	listed[name] = true
end
for _, name in fs.readDir("docs/design") do
	if not listed[name] then
		table.insert(problems, `docs/DESIGN.md doesn't list docs/design/{name}`)
	end
end
assert(#problems == 0, `Fix these pages:\n{table.concat(problems, "\n")}`)
print("ok: every link between our pages leads somewhere, and the index lists every page of the design doc")

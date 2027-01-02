-- `lune run handoff` lists the requests in docs/handoff/ that are open, blocked or changed in the last two days. With `all`
-- it lists every request and what is late. It only fails when a request is missing something, such as its owner.
local fs = require("@lune/fs")
local process = require("@lune/process")

local HandoffRules = require("./handoffRules")

local function exists(path: string): boolean
	return fs.isFile(path) or fs.isDir(path)
end

local pages: { [string]: string } = { ["docs/HANDOFF.md"] = fs.readFile("docs/HANDOFF.md") }
for _, name in fs.readDir("docs/handoff") do
	pages[`docs/handoff/{name}`] = fs.readFile(`docs/handoff/{name}`)
end

local showAll, now = process.args[1] == "all", os.time()
local hidden = 0
for _, each in HandoffRules.requests(pages) do
	if showAll or HandoffRules.isCurrent(each, now) then
		print(`{each.id} {each.fields.Status}, {each.fields.Owner}: {each.title}`)
	else
		hidden += 1
	end
end

local problems, flags = HandoffRules.check(pages, now, exists)
for _, flag in flags do
	-- GitHub shows a line like this as a warning on the pull request.
	if process.env.GITHUB_ACTIONS then
		print(`::warning file={flag.page},line={flag.line}::{flag.text}`)
	elseif showAll then
		print(`LATE {flag.page}:{flag.line}: {flag.text}`)
	end
end
for _, problem in problems do
	print(`{problem.page}:{problem.line}: {problem.text}`)
end
print(`{hidden} more requests, {#flags} late or out of date, {#problems} unusable. Each is docs/handoff/<number>.md.`)
if #problems > 0 then
	process.exit(1)
end

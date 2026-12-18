-- Run `lune run handoff` to see which requests in docs/HANDOFF.md are unanswered or out of date. It only fails when a
-- request is missing something, such as its owner.
local fs = require("@lune/fs")
local process = require("@lune/process")

local HandoffRules = require("./handoffRules")

local FILE = "docs/HANDOFF.md"

local function exists(path: string): boolean
	return fs.isFile(path) or fs.isDir(path)
end

local problems, flags = HandoffRules.check(fs.readFile(FILE), os.time(), exists)
for _, flag in flags do
	-- GitHub shows a line like this as a warning on the pull request.
	local start = if process.env.GITHUB_ACTIONS then `::warning file={FILE},line={flag.line}::` else "LATE "
	print(`{start}{FILE}:{flag.line}: {flag.text}`)
end
for _, problem in problems do
	print(`{FILE}:{problem.line}: {problem.text}`)
end
print(`{#flags} late or out of date, {#problems} unusable.`)
if #problems > 0 then
	process.exit(1)
end

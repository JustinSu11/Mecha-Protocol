--!strict
-- The builds a player went through while editing, so they can undo and redo.
local BuildRules = require("./BuildRules")

local BuildHistory = {}

-- `past` ends with the build before `now`, and `future` ends with the one undone last.
export type History = { past: { BuildRules.Build }, now: BuildRules.Build, future: { BuildRules.Build } }

-- How many steps back a player can go.
BuildHistory.LIMIT = 100

function BuildHistory.new(build: BuildRules.Build): History
	return { past = {}, now = build, future = {} }
end

-- Records an edit. An edit that changed nothing isn't a step, and a new edit forgets what was undone.
function BuildHistory.push(history: History, build: BuildRules.Build)
	if build == history.now then
		return
	end
	table.insert(history.past, history.now)
	if #history.past > BuildHistory.LIMIT then
		table.remove(history.past, 1)
	end
	history.now = build
	table.clear(history.future)
end

-- Both return whether there was anything to go back or forward to.
function BuildHistory.undo(history: History): boolean
	local before = table.remove(history.past)
	if not before then
		return false
	end
	table.insert(history.future, history.now)
	history.now = before
	return true
end

function BuildHistory.redo(history: History): boolean
	local after = table.remove(history.future)
	if not after then
		return false
	end
	table.insert(history.past, history.now)
	history.now = after
	return true
end

return BuildHistory

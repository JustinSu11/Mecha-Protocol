--!strict
local BuildEdit = require("../src/shared/BuildEdit")
local BuildHistory = require("../src/shared/BuildHistory")
local StarterKit = require("../src/shared/StarterKit")

local first = StarterKit.build
local history = BuildHistory.new(first)
assert(not BuildHistory.undo(history) and not BuildHistory.redo(history), "A new history has nowhere to go")

local second = BuildEdit.remove(first, 8)
local third = BuildEdit.remove(second, 7)
BuildHistory.push(history, second)
BuildHistory.push(history, third)
BuildHistory.push(history, third)
assert(#history.past == 2, "An edit that changed nothing isn't a step")

assert(BuildHistory.undo(history) and history.now == second)
assert(BuildHistory.undo(history) and history.now == first)
assert(not BuildHistory.undo(history) and history.now == first)
assert(BuildHistory.redo(history) and history.now == second)
assert(BuildHistory.redo(history) and history.now == third)
assert(not BuildHistory.redo(history))

-- A new edit after an undo forgets what was undone.
BuildHistory.undo(history)
local other = BuildEdit.remove(second, 6)
BuildHistory.push(history, other)
assert(not BuildHistory.redo(history) and history.now == other)
assert(BuildHistory.undo(history) and history.now == second)

-- Only the latest steps are kept.
local long = BuildHistory.new(first)
for _ = 1, BuildHistory.LIMIT + 20 do
	BuildHistory.push(long, table.clone(first))
end
local steps = 0
while BuildHistory.undo(long) do
	steps += 1
end
assert(steps == BuildHistory.LIMIT and long.now ~= first, "The oldest steps are forgotten")
print("ok: undo, redo, edits after an undo and the step limit")

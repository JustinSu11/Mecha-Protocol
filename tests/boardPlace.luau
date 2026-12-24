--!strict
-- A player who isn't in the weekly top 50 still sees their own score, with the real server code and data stores in
-- memory.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local Archive = require("../src/shared/Archive")

assert(Archive.ownLine(nil, 4210, 5039) == "You: 4,210. 830 more to reach the top 50.")
assert(Archive.ownLine(12, 9000, 5039) == "You: #12 with 9,000.")
assert(string.find(Archive.ownLine(nil, 0, 5039), "Play a match", 1, true), "No score yet: how to get on")
assert(not string.find(Archive.ownLine(nil, 6000, 5039), "more to", 1, true), "Nothing is missing above 50th place")
assert(not string.find(Archive.ownLine(nil, 4210, nil), "more to", 1, true), "Places are still free")

-- This week's board: 60 pilots, so the 50th has 5,039. Pilot 100 has 4,210, and pilot 101 didn't score.
local board: { [string]: number } = { ["100"] = 4210 }
for id = 1, 60 do
	board[tostring(id)] = 5039 + (50 - id) * 10
end
local reads = 0
local store = {
	GetAsync = function(_, key: string): number?
		reads += 1
		return board[key]
	end,
	IncrementAsync = function(_, key: string, by: number)
		board[key] = (board[key] or 0) + by
		return board[key]
	end,
	GetSortedAsync = function(_, _, size: number)
		local page = {}
		for key, value in board do
			table.insert(page, { key = key, value = value })
		end
		table.sort(page, function(a, b)
			return a.value > b.value
		end)
		for index = #page, size + 1, -1 do
			page[index] = nil
		end
		return {
			GetCurrentPage = function()
				return page
			end,
		}
	end,
}
local records = {
	GetAsync = function()
		return nil
	end,
	UpdateAsync = function(_, _, change)
		change(nil)
	end,
}
local services = {
	DataStoreService = {
		GetDataStore = function()
			return records
		end,
		GetOrderedDataStore = function()
			return store
		end,
	},
	Players = {
		GetNameFromUserIdAsync = function()
			return "Pilot"
		end,
	},
}
local Showcase = luau.load(fs.readFile("src/server/Showcase.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string): any
				return (services :: any)[name]
					or {
						Shared = setmetatable({}, {
							__index = function(_, module: string)
								return module
							end,
						}),
					}
			end,
		},
		require = function(name: string): any
			return (require :: any)(`../src/shared/{name}`)
		end,
		warn = function() end,
	},
})()
Showcase.start()

local rows = Showcase.board(100)
assert(#rows == 50)
assert(Showcase.ownLine(100, rows) == "You: 4,210. 830 more to reach the top 50.")
Showcase.ownLine(100, rows)
assert(reads == 1, "Their score is read once, not at every look")
assert(Showcase.ownLine(1, rows) == "You: #1 with 5,529.", "Someone on the list needs no read")
assert(string.find(Showcase.ownLine(101, rows), "Play a match", 1, true))
reads = 0
Showcase.record({ UserId = 100 }, 300, {})
assert(Showcase.ownLine(100, rows) == "You: 4,510. 530 more to reach the top 50.", "A match counts at once")
assert(reads == 0, "Adding the score already told what it is now")

print("ok: your own place on the weekly board")

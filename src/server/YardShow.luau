--!strict
-- Shows the mechs of the best pilots on the big screens of the yard, one after the other. Justin decided on 2026-12-24 that
-- only high performers get there. For now those are the first ones on this week's leaderboard. src/client/YardScreens.luau
-- draws them, and a screen only needs a YardShow.Turn, so the best can come from somewhere else too.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MechLayout = require(ReplicatedStorage.Shared.MechLayout)
local Turns = require(ReplicatedStorage.Shared.YardShow)
local Docks = require(script.Parent.Docks)
local Showcase = require(script.Parent.Showcase)

local YardShow = {}

-- The best of this week whose mech can be shown. Showcase keeps the board for a few minutes, so asking often is fine.
local function best(): { Showcase.Row }
	local worked, rows = pcall(Showcase.board, 0)
	if not worked then
		warn(`The yard's screens can't read the board: {rows}`)
		return {}
	end
	local found: { Showcase.Row } = {}
	for _, row in rows do
		if #found < Turns.MOST and row.build and #MechLayout.problems(row.build) == 0 then
			table.insert(found, row)
		end
	end
	return found
end

function YardShow.start()
	if #CollectionService:GetTagged(Turns.SCREEN) == 0 then
		return
	end
	local remote = Instance.new("RemoteEvent")
	remote.Name = "YardShow"
	remote.Parent = ReplicatedStorage
	task.spawn(function()
		local last = 0
		while true do
			local viewers: { Player } = {}
			for _, player in Players:GetPlayers() do
				if Docks.isOutOfMatch(player) then
					table.insert(viewers, player)
				end
			end
			local rows = if #viewers > 0 then best() else {}
			last = if last < #rows then last + 1 else 1
			local row = rows[last]
			if row and row.build then
				local turn: Turns.Turn = {
					id = row.owner,
					name = row.ownerName,
					place = row.rank,
					note = `No. {row.rank} this week`,
					score = row.score,
					build = row.build,
					at = last,
					count = #rows,
				}
				for _, viewer in viewers do
					remote:FireClient(viewer, turn)
				end
			end
			task.wait(Turns.SECONDS)
		end
	end)
end

return YardShow

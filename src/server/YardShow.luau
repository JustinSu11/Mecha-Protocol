--!strict
-- Shows the mechs of the lobby's top performers on the big screens of the yard, one after the other. Justin decided on
-- 2026-12-24 that they are "top performers in the lobby based off of their stats". src/client/YardScreens.luau draws them.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local Looks = require(ReplicatedStorage.Shared.Looks)
local MechLayout = require(ReplicatedStorage.Shared.MechLayout)
local PilotStats = require(ReplicatedStorage.Shared.PilotStats)
local Turns = require(ReplicatedStorage.Shared.YardShow)
local Docks = require(script.Parent.Docks)
local PilotFiles = require(script.Parent.PilotFiles)
local PlayerData = require(script.Parent.PlayerData)

local YardShow = {}

-- The player's mech in the look it wears, or nothing if it can't be built right now.
local function mechOf(player: Player): BuildRules.Build?
	local save = PlayerData.get(player)
	local build = save and save.builds[save.selected]
	if not save or not build or #MechLayout.problems(build) > 0 then
		return nil
	end
	local look = Looks.worn(save.extras)
	return if look then Looks.painted(build, look) else build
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
			-- The lobby is everyone who isn't in a match.
			local lobby: { [number]: Player } = {}
			for _, player in Players:GetPlayers() do
				if Docks.isOutOfMatch(player) then
					lobby[player.UserId] = player
				end
			end
			local lines: { PilotStats.Line } = {}
			for _, line in PilotFiles.here() do
				if lobby[line.id] then
					table.insert(lines, line)
				end
			end
			local best: { { line: PilotStats.Line, mech: BuildRules.Build } } = {}
			for _, line in Turns.ranked(lines) do
				local mech = if #best < Turns.MOST then mechOf(lobby[line.id]) else nil
				if mech then
					table.insert(best, { line = line, mech = mech })
				end
			end
			last = if last < #best then last + 1 else 1
			local now = best[last]
			local turn: Turns.Turn? = if now
				then {
					id = now.line.id,
					name = now.line.name,
					place = last,
					count = #best,
					notes = Turns.notes(now.line.sheet),
					build = now.mech,
				}
				else nil
			for _, viewer in lobby do
				remote:FireClient(viewer, turn)
			end
			task.wait(Turns.SECONDS)
		end
	end)
end

return YardShow

--!strict
-- Gives the pilots in the hangar turns on the big screens of the yard. Mechs that are out in the yard go first: the docked
-- ones only get turns while nobody is out. src/client/YardScreens.luau draws them. A screen only needs a YardShow.Turn, so
-- what it shows can come from anywhere.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local Looks = require(ReplicatedStorage.Shared.Looks)
local MechLayout = require(ReplicatedStorage.Shared.MechLayout)
local Turns = require(ReplicatedStorage.Shared.YardShow)
local Docks = require(script.Parent.Docks)
local PilotFiles = require(script.Parent.PilotFiles)
local PlayerData = require(script.Parent.PlayerData)

local YardShow = {}

-- The number of the bay whose dock is closest to where the player's mech lives.
local function bayOf(docks: Instance, player: Player): number
	local home, best, bay = Docks.homeOf(player), math.huge, 0
	for _, dock in docks:GetChildren() do
		local number = tonumber(string.match(dock.Name, "%d+$"))
		if home and number and dock:IsA("Model") then
			local away = (dock:GetPivot().Position - home).Magnitude
			if away < best then
				best, bay = away, number
			end
		end
	end
	return bay
end

local function turnOf(docks: Instance, player: Player, at: number, count: number): Turns.Turn?
	local file, save = PilotFiles.of(player.UserId), PlayerData.get(player)
	if not file or not save or #MechLayout.problems(file.build) > 0 then
		return nil
	end
	local look = Looks.worn(save.extras)
	local build: BuildRules.Build = if look then Looks.painted(file.build, look) else file.build
	return {
		id = file.id,
		name = file.name,
		level = file.sheet.level,
		note = file.title,
		bay = bayOf(docks, player),
		isOut = not Docks.isDocked(player),
		build = build,
		at = at,
		count = count,
	}
end

function YardShow.start(yard: Model)
	local ring = yard:FindFirstChild("HangarRing")
	local docks = ring and ring:FindFirstChild("Docks")
	if not docks or #CollectionService:GetTagged(Turns.SCREEN) == 0 then
		return
	end
	local remote = Instance.new("RemoteEvent")
	remote.Name = Turns.REMOTE
	remote.Parent = ReplicatedStorage
	task.spawn(function()
		local last: number? = nil
		while true do
			local here: { Player }, out: { number }, docked: { number } = {}, {}, {}
			for _, player in Players:GetPlayers() do
				if Docks.isOutOfMatch(player) then
					table.insert(here, player)
					table.insert(if Docks.isDocked(player) then docked else out, player.UserId)
				end
			end
			local ids = if #out > 0 then out else docked
			local id, at = Turns.next(ids, last)
			local player = if id then Players:GetPlayerByUserId(id) else nil
			local turn = if player then turnOf(docks, player, at, #ids) else nil
			last = id
			if turn then
				for _, viewer in here do
					remote:FireClient(viewer, turn)
				end
			end
			task.wait(Turns.SECONDS)
		end
	end)
end

return YardShow

--!strict
-- The tablet asks for the leaderboard and the archive, and to upload, remove, copy or report builds.
-- Uploads use the player's saved build, and copies come from the archive. The ID a client sends with a
-- copy, removal or report only says which upload it saw.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Archive = require(ReplicatedStorage.Shared.Archive)
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local MechLayout = require(ReplicatedStorage.Shared.MechLayout)
local ReadyBuilds = require(ReplicatedStorage.Shared.ReadyBuilds)
local LookupBudget = require(script.Parent.Parent.LookupBudget)
local PlayerData = require(script.Parent.Parent.PlayerData)
local Showcase = require(script.Parent.Parent.Showcase)

local Tablet = {}

-- Seconds a player has to wait between two requests, and between two of the same kind.
local SHORTEST_GAP = 0.5
local WAIT: { [string]: number } = { upload = 30, copy = 5, remove = 2, report = 10 }
-- A refused or failed upload shares nothing, so it only waits long enough to spare the text filter.
local REFUSED_UPLOAD_WAIT = 3
local TRY_AGAIN = "The archive can't be reached right now. Try again in a minute."

local function isSlot(value: number): boolean
	return value % 1 == 0 and value >= 1 and value <= Archive.MAX_UPLOADS
end

local function isUserId(value: number): boolean
	return value % 1 == 0 and value > 0 and value < 2 ^ 53
end

function Tablet.start()
	Showcase.start()
	local ask = Instance.new("RemoteFunction")
	ask.Name = "Tablet"
	ask.Parent = ReplicatedStorage

	local last: { [Player]: { [string]: number } } = {}
	-- Players whose last request is still running.
	local busy: { [Player]: boolean } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
		busy[player] = nil
	end)

	-- Returns whether it worked, then the answer or a problem to show. The board also comes with a line about the viewer.
	ask.OnServerInvoke = function(
		player: Player,
		action: unknown,
		a: unknown,
		b: unknown,
		c: unknown
	): (boolean, ...unknown)
		if type(action) ~= "string" then
			return false, "That isn't a request"
		end
		local now = os.clock()
		local times = last[player] or {}
		last[player] = times
		if busy[player] then
			return false, "Please wait a moment"
		end
		if now - (times.any or 0) < SHORTEST_GAP or now - (times[action] or 0) < (WAIT[action] or 0) then
			return false, "Please wait a moment"
		end
		local data = PlayerData.get(player)
		if not data then
			return false, "Your save is still loading"
		end

		local answer: unknown = nil
		local problem: string? = nil
		local you: string? = nil
		busy[player] = true
		local ok, failure = pcall(function()
			if action == "board" then
				local rows = Showcase.board(player.UserId)
				answer = rows
				-- The board still shows if only the viewer's own score can't be read.
				local read, line = pcall(Showcase.ownLine, player.UserId, rows)
				if read then
					you = line
				else
					warn(`The board couldn't read the score of {player.UserId}: {line}`)
				end
			elseif action == "browse" and (a == "copies" or a == "newest") then
				answer = Showcase.browse(a, player.UserId)
			elseif action == "uploads" and type(a) == "number" and isUserId(a) then
				if a ~= player.UserId and not Showcase.knows(a) and not LookupBudget.take(player) then
					problem = "Please wait a moment"
				else
					answer = Showcase.uploads(a, player.UserId)
				end
			elseif action == "upload" and type(a) == "string" then
				local build = data.builds[data.selected]
				local problems = BuildRules.problems(build, data.owned)
				if #problems == 0 then
					problems = MechLayout.problems(build)
				end
				if #problems > 0 then
					problem = "Only a mech that is ready to fight can be uploaded"
				elseif not Archive.readName(a) then
					problem = `Give it a name of 1 to {Archive.NAME_LENGTH} characters`
				else
					problem = Showcase.upload(player, a, build)
					if not problem then
						answer = Showcase.uploads(player.UserId, player.UserId)
					end
				end
			elseif action == "remove" and type(a) == "number" and isSlot(a) then
				local id = Archive.readId(b)
				if id and not ReadyBuilds.find(id) then
					Showcase.remove(player, a, id)
					answer = Showcase.uploads(player.UserId, player.UserId)
				else
					problem = "That isn't a request"
				end
			elseif action == "copy" and a == ReadyBuilds.OWNER then
				-- The ready-made builds are in the game itself, so this needs no data store and counts no copy.
				local id = Archive.readId(c)
				local ready = id and ReadyBuilds.find(id)
				if ready then
					answer = ready.build
				else
					problem = "That build isn't in the archive anymore"
				end
			elseif action == "copy" and type(a) == "number" and type(b) == "number" and isUserId(a) and isSlot(b) then
				local id = Archive.readId(c)
				answer = if id then Showcase.copy(player, a, b, id) else nil
				if not answer then
					problem = "That build isn't in the archive anymore"
				end
			elseif action == "report" and type(a) == "number" and type(b) == "number" and isUserId(a) and isSlot(b) then
				local id = Archive.readId(c)
				if id then
					Showcase.report(player, a, b, id)
				end
			else
				problem = "That isn't a request"
			end
		end)
		busy[player] = nil
		times.any = now
		if action == "upload" and (problem or not ok) then
			times[action] = now - WAIT.upload + REFUSED_UPLOAD_WAIT
		elseif WAIT[action] then
			times[action] = now
		end
		if not ok then
			warn(`Tablet {action} for {player.UserId} failed: {failure}`)
			return false, TRY_AGAIN
		end
		if problem then
			return false, problem
		end
		return true, answer, you
	end
end

return Tablet

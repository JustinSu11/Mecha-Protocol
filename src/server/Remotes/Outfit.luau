--!strict
-- The outfit editor asks what the pilot wears and has saved, and to wear, save, delete, share or buy an outfit. An
-- outfit comes as text, and Outfit.read turns down everything that isn't one.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Clothes = require(ReplicatedStorage.Shared.Outfit)
local Docks = require(script.Parent.Parent.Docks)
local LookupBudget = require(script.Parent.Parent.LookupBudget)
local Outfits = require(script.Parent.Parent.Outfits)
local PlayerData = require(script.Parent.Parent.PlayerData)

local Outfit = {}

-- Seconds between two requests, and between two of the same kind.
local SHORTEST_GAP = 0.2
local WAIT: { [string]: number } = { wear = 0.4, share = 3, find = 1, buy = 1 }
local WAIT_PLEASE = "Please wait a moment"
local TRY_AGAIN = "That didn't work. Try again in a minute."

-- An outfit as our own text, so nothing a client added to it is ever kept.
local function clean(raw: unknown): string?
	local outfit = Clothes.read(raw)
	return if outfit then Clothes.write(outfit) else nil
end

-- The things to buy: at least one, each one once, and not more than Roblox's window takes.
local function readItems(raw: unknown): { Outfits.Item }?
	if type(raw) ~= "table" then
		return nil
	end
	local list = raw :: { [unknown]: unknown }
	local items: { Outfits.Item } = {}
	local seen: { [string]: boolean } = {}
	for at = 1, Clothes.MOST_BOUGHT do
		local entry = list[at]
		if entry == nil then
			break
		elseif type(entry) ~= "table" then
			return nil
		end
		local item = entry :: { [unknown]: unknown }
		local id, isBundle = item.id, item.isBundle == true
		local key = `{id} {isBundle}`
		if type(id) ~= "number" or not Clothes.isId(id) or seen[key] then
			return nil
		end
		seen[key] = true
		table.insert(items, { id = id, isBundle = isBundle })
	end
	return if #items > 0 then items else nil
end

function Outfit.start()
	Outfits.start()
	local ask = Instance.new("RemoteFunction")
	ask.Name = "Outfit"
	ask.Parent = ReplicatedStorage

	local last: { [Player]: { [string]: number } } = {}
	-- Players whose last request is still running.
	local busy: { [Player]: boolean } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player], busy[player] = nil, nil
	end)

	local function answer(player: Player, action: string, value: unknown): (boolean, unknown)
		if action == "open" then
			local avatar, worn, saved = Outfits.of(player)
			if not avatar then
				return false, "Your avatar is still loading"
			end
			return true, { own = avatar, worn = worn, saved = saved }
		elseif action == "drop" then
			if type(value) ~= "number" then
				return false, "That isn't a request"
			end
			return true, PlayerData.dropOutfit(player, value)
		elseif action == "buy" then
			local items = readItems(value)
			return items ~= nil and Outfits.offer(player, items), TRY_AGAIN
		elseif action == "find" then
			local code = Clothes.readCode(value)
			if not code then
				return false, "A code has 8 letters and numbers"
			elseif not LookupBudget.take(player) then
				return false, WAIT_PLEASE
			end
			local found = Outfits.find(code)
			return found ~= nil, found or "Nobody shared an outfit with that code"
		elseif action == "wear" and value == nil then
			return Outfits.wear(player, nil), TRY_AGAIN
		end
		local text = clean(value)
		if not text then
			return false, "That isn't an outfit"
		elseif action == "wear" then
			return Outfits.wear(player, text), "Something in it can't be worn here"
		elseif text == "" then
			return false, "Put something on first"
		elseif action == "save" then
			local saved = PlayerData.keepOutfit(player, text)
			return saved ~= nil, saved or `You can keep {Clothes.MOST_SAVED} outfits. Delete one first.`
		elseif action == "share" then
			return true, Outfits.share(text)
		end
		return false, "That isn't a request"
	end

	-- Returns whether it worked, then the answer or a problem to show.
	ask.OnServerInvoke = function(player: Player, action: unknown, value: unknown): (boolean, unknown)
		if type(action) ~= "string" then
			return false, "That isn't a request"
		end
		local now = os.clock()
		local times = last[player] or {}
		last[player] = times
		if
			busy[player]
			or now - (times.any or 0) < SHORTEST_GAP
			or now - (times[action] or 0) < (WAIT[action] or 0)
		then
			return false, WAIT_PLEASE
		elseif not PlayerData.get(player) then
			return false, "Your save is still loading"
		elseif not Docks.isDocked(player) then
			return false, "Get out of your mech first"
		end
		times.any = now
		if WAIT[action] then
			times[action] = now
		end
		busy[player] = true
		local ok, worked, result = pcall(answer, player, action, value)
		busy[player] = nil
		if not ok then
			warn(`Outfit {action} for {player.UserId} failed: {worked}`)
			return false, TRY_AGAIN
		end
		return worked, result
	end
end

return Outfit

--!strict
-- Dresses pilots in things from Roblox's Marketplace, as in Brookhaven: anyone may wear anything here for free, and it
-- is only theirs outside this game once they buy it. The player's own avatar waits underneath.
local DataStoreService = game:GetService("DataStoreService")
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Outfit = require(ReplicatedStorage.Shared.Outfit)
local OutfitBody = require(ReplicatedStorage.Shared.OutfitBody)
local Docks = require(script.Parent.Docks)
local PlayerData = require(script.Parent.PlayerData)
local Tracking = require(script.Parent.Tracking)

local Outfits = {}

-- One thing to buy, as the client names it.
export type Item = { id: number, isBundle: boolean }

-- The avatar each player came with.
local own: { [Player]: HumanoidDescription } = {}
-- Players whose body is changing right now. Roblox loads each new thing first, and two changes at once would mix.
local changing: { [Player]: boolean } = {}

local function humanoidOf(player: Player): Humanoid?
	local character = player.Character
	return if character then character:FindFirstChildOfClass("Humanoid") else nil
end

-- Puts an outfit on the pilot's body, or their own avatar with nothing. Returns whether it worked.
local function dress(player: Player, text: string?): boolean
	while changing[player] do
		task.wait()
	end
	local avatar, humanoid = own[player], humanoidOf(player)
	local outfit = if text then Outfit.read(text) else nil
	if not avatar or not humanoid or (text and not outfit) then
		return false
	end
	changing[player] = true
	local ok, problem = pcall(function()
		local description = if outfit then OutfitBody.dress(avatar, outfit) else avatar
		-- `Always` keeps a made-up id from loading anything but the kind of thing it says it is.
		humanoid:ApplyDescriptionAsync(description, Enum.AssetTypeVerification.Always)
	end)
	changing[player] = nil
	if not ok then
		warn(`An outfit of {player.UserId} didn't load: {problem}`)
	end
	-- New limbs, so what a rig set on the old ones is gone.
	if player.Character and Docks.piloted(player) then
		Docks.setInRig(player.Character, true)
	end
	return ok
end

-- What the editor opens with: their own avatar, what they wear on top of it if anything, and what they saved.
function Outfits.of(player: Player): (string?, string?, { string })
	local avatar, save = own[player], PlayerData.get(player)
	if not avatar or not save then
		return nil, nil, {}
	end
	return Outfit.write(OutfitBody.read(avatar)), save.outfit, save.outfits
end

-- Changes what the pilot wears, or goes back to their own avatar with nothing. If something doesn't load, they keep
-- what they had on.
function Outfits.wear(player: Player, text: string?): boolean
	local save = PlayerData.get(player)
	if not save then
		return false
	end
	if not dress(player, text) then
		dress(player, save.outfit)
		return false
	end
	save.outfit = text
	return true
end

-- Opens Roblox's own purchase window. Roblox takes the Robux and hands the things out. We only ever ask.
function Outfits.offer(player: Player, items: { Item }): boolean
	local lines = {}
	for at, item in items do
		lines[at] = {
			Type = if item.isBundle
				then Enum.MarketplaceProductType.AvatarBundle
				else Enum.MarketplaceProductType.AvatarAsset,
			Id = string.format("%.0f", item.id),
		}
	end
	local ok, problem = pcall(function()
		MarketplaceService:PromptBulkPurchase(player, lines, {})
	end)
	if not ok then
		warn(`The purchase window for an outfit of {player.UserId} didn't open: {problem}`)
	end
	return ok
end

local function codes(): DataStore
	return DataStoreService:GetDataStore("OutfitCodes")
end

-- The code that lets anyone wear this outfit too. Errors if Roblox can't store it.
function Outfits.share(text: string): string
	local code = Outfit.code(text)
	codes():SetAsync(code, text)
	return code
end

-- The outfit behind a code, or nothing if nobody shared that one. Errors if Roblox can't be reached.
function Outfits.find(code: string): string?
	local text: unknown = codes():GetAsync(code)
	return if type(text) == "string" and Outfit.read(text) then text else nil
end

function Outfits.start()
	-- Without this, a game can only sell what Roblox itself or the game's owner made.
	workspace.AllowThirdPartySales = true

	-- Roblox gives every new body the player's own avatar first.
	local function wake(player: Player, character: Model)
		local humanoid = character:FindFirstChildOfClass("Humanoid")
		if humanoid and not own[player] then
			own[player] = humanoid:GetAppliedDescription()
		end
		local save = PlayerData.wait(player)
		if save and save.outfit and player.Character == character then
			dress(player, save.outfit)
		end
	end
	local function join(player: Player)
		player.CharacterAppearanceLoaded:Connect(function(character)
			wake(player, character)
		end)
		if player.Character and player:HasAppearanceLoaded() then
			wake(player, player.Character)
		end
	end
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		task.spawn(join, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		own[player], changing[player] = nil, nil
	end)
	MarketplaceService.PromptBulkPurchaseFinished:Connect(function(player, status, results)
		local spent: unknown = results.RobuxSpent
		if
			player:IsA("Player")
			and status == Enum.MarketplaceBulkPurchasePromptStatus.Completed
			and type(spent) == "number"
			and spent > 0
		then
			Tracking.event(player, "OutfitBought", spent)
		end
	end)
end

return Outfits

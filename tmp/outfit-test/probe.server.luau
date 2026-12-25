-- For a local copy only. Prints lines that start with OUTFITTEST. It never asks to buy anything.
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

-- Gives the player a new body, as after a death.
local respawn = Instance.new("RemoteFunction")
respawn.Name = "OutfitProbeRespawn"
respawn.OnServerInvoke = function(player)
	player:LoadCharacterAsync()
	return true
end
respawn.Parent = game:GetService("ReplicatedStorage")

MarketplaceService.PromptBulkPurchaseFinished:Connect(function(_, status, results)
	print("OUTFITTEST the purchase window closed:", status.Name, "spent", results.RobuxSpent)
end)
Players.PlayerAdded:Connect(function(player)
	player.CharacterAppearanceLoaded:Connect(function()
		print("OUTFITTEST a body has loaded")
	end)
end)
task.wait(5)
local ok, value = pcall(function()
	return workspace.AllowThirdPartySales
end)
print("OUTFITTEST AllowThirdPartySales is", ok, value)

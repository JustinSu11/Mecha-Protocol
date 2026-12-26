--!strict
-- For a local copy only. With the attribute FilmCrate on the Workspace set to true, every Kingpin Crate has the part in it whose opening is
-- the film. Everything else goes the way it does in the game. Without the attribute nothing changes.
local Server = game:GetService("ServerScriptService"):WaitForChild("Server") :: any
local PlayerData = require(Server.PlayerData) :: any
local open = PlayerData.openCrates
PlayerData.openCrates = function(player: Player, id: string, choice: string, many: boolean): ({ string }?, number)
	local parts, dry = open(player, id, choice, many)
	if parts and id == "Kingpin" and workspace:GetAttribute("FilmCrate") == true then
		parts[1] = "ForbiddenRailgun"
	end
	return parts, dry
end
print("FILM ready on the server: workspace attribute FilmCrate")

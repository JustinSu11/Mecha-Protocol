-- Opens the built place, confirms the entry scripts are where Roblox runs them,
-- and saves the instance tree to proof/. It does not run the game: playtest in Studio for that.
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")

local EXPECTED = {
	{ "ServerScriptService", "Server", "Main" },
	{ "StarterPlayer", "StarterPlayerScripts", "Client", "Main" },
	{ "ReplicatedStorage", "Shared", "GameConfig" },
	-- Reaches a player before the rest of the game, with every module it uses beside it.
	{ "ReplicatedFirst", "Join", "Join" },
	{ "ReplicatedFirst", "Join", "LoadingWords" },
}

local place = roblox.deserializePlace(fs.readFile("build/Mecha-Protocol.rbxl"))

for _, path in EXPECTED do
	local current: any = place
	for _, name in path do
		current = current:FindFirstChild(name)
		assert(current, `Missing from the built place: {table.concat(path, ".")}`)
	end
end

local lines = {}
for _, instance in place:GetDescendants() do
	table.insert(lines, `{instance:GetFullName()} ({instance.ClassName})`)
end
table.sort(lines)
fs.writeFile("proof/place-tree.txt", table.concat(lines, "\n") .. "\n")

local GameConfig = require("../src/shared/GameConfig")
assert(GameConfig.MaxSquadSize == 3, "Squads are solo, pairs or trios")

print(`ok: {#lines} instances, tree saved to proof/place-tree.txt`)

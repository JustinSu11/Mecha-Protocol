--!strict
-- For a local copy only. `workspace:SetAttribute("BreakShields", 2)` breaks the shields of the two enemies closest to the
-- first player's mech in the same moment. It prints lines that start with SHIELD.
local Players = game:GetService("Players")
local Server = game:GetService("ServerScriptService"):WaitForChild("Server") :: any
local MechHealth = require(Server.MechHealth) :: any
local mechs = workspace:WaitForChild("Mechs")

workspace:GetAttributeChangedSignal("BreakShields"):Connect(function()
	local count = workspace:GetAttribute("BreakShields")
	local player = Players:GetPlayers()[1]
	local own = player and mechs:FindFirstChild(tostring(player.UserId)) :: Model?
	if typeof(count) ~= "number" or not own then
		return
	end
	workspace:SetAttribute("BreakShields", nil)
	local at = own:GetPivot().Position
	local near: { any } = {}
	for _, mech in MechHealth.enemiesOf(own) do
		local left = mech:GetAttribute("Shield")
		if typeof(left) == "number" and left > 0 then
			table.insert(near, { mech = mech, left = left, away = (mech:GetPivot().Position - at).Magnitude })
		end
	end
	table.sort(near, function(a, b)
		return a.away < b.away
	end)
	for i = 1, math.min(count, #near) do
		local one = near[i]
		for _, block in one.mech:GetChildren() do
			local index = block:GetAttribute("Index")
			if typeof(index) == "number" then
				MechHealth.hitPart(one.mech, index, one.left, own, "Shot")
				break
			end
		end
		print(
			"SHIELD broke",
			one.mech.Name,
			`{math.round(one.away)} studs away, had {one.left}, now {one.mech:GetAttribute("Shield")}`
		)
	end
end)
print("SHIELD ready")

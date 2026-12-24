--!strict
-- A player picks which kind of weapon their mech fires. The server checks that the mech carries that kind.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local WeaponPick = require(ReplicatedStorage.Shared.WeaponPick)

local PickWeapon = {}

local SHORTEST_GAP = 0.1
local LONGEST_NAME = 40

-- `mechOf` says which mech a player is piloting.
function PickWeapon.start(mechOf: (Player) -> Model?)
	local ask = Instance.new("RemoteEvent")
	ask.Name = "PickWeapon"
	ask.Parent = ReplicatedStorage
	local last: { [Player]: number } = {}
	-- A pick that came too soon after the last one. The newest one counts when its moment comes, so the mech fires what
	-- the HUD shows, and a flood of picks still changes it only that often.
	local waiting: { [Player]: string } = {}
	Players.PlayerRemoving:Connect(function(player)
		last[player], waiting[player] = nil, nil
	end)
	local function pick(player: Player, kind: string)
		last[player] = os.clock()
		local mech = mechOf(player)
		if mech and table.find(WeaponPick.kinds(WeaponPick.ids(mech)), kind) then
			mech:SetAttribute("Weapon", kind)
		end
	end
	ask.OnServerEvent:Connect(function(player: Player, kind: unknown)
		if type(kind) ~= "string" or #kind > LONGEST_NAME then
			return
		end
		if waiting[player] then
			waiting[player] = kind
			return
		end
		local early = (last[player] or 0) + SHORTEST_GAP - os.clock()
		if early <= 0 then
			pick(player, kind)
			return
		end
		waiting[player] = kind
		task.delay(early, function()
			local newest = waiting[player]
			waiting[player] = nil
			if newest then
				pick(player, newest)
			end
		end)
	end)
end

return PickWeapon

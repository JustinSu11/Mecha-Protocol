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
	Players.PlayerRemoving:Connect(function(player)
		last[player] = nil
	end)
	ask.OnServerEvent:Connect(function(player: Player, kind: unknown)
		local now = os.clock()
		if now - (last[player] or 0) < SHORTEST_GAP then
			return
		end
		last[player] = now
		if type(kind) ~= "string" or #kind > LONGEST_NAME then
			return
		end
		local mech = mechOf(player)
		if mech and table.find(WeaponPick.kinds(WeaponPick.ids(mech)), kind) then
			mech:SetAttribute("Weapon", kind)
		end
	end)
end

return PickWeapon

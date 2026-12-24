--!strict
-- Two quick picks: the last one wins, as the HUD shows it, and a flood of picks changes the mech only a few times a
-- second. The server's real remote runs on a stand-in clock.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local WeaponPick = require("../src/shared/WeaponPick")

local now = 100
local waiting: { { at: number, run: () -> () } } = {}
local function pass(seconds: number)
	local ends = now + seconds
	while true do
		table.sort(waiting, function(a, b)
			return a.at < b.at
		end)
		local due = waiting[1]
		if not due or due.at > ends then
			break
		end
		table.remove(waiting, 1)
		now = due.at
		due.run()
	end
	now = ends
end
local send: (player: any, kind: unknown) -> ()
local leave: (player: any) -> ()
local changes = 0
local picked: unknown = nil
local mech: any = {
	GetChildren = function()
		local guns = {}
		for index, id in { "JunkCannon", "JunkMachineGun", "JunkFlak" } do
			local block = roblox.Instance.new("Part")
			block.Name = id
			block:SetAttribute("Index", index)
			table.insert(guns, block)
		end
		return guns
	end,
	GetAttribute = function() end,
	SetAttribute = function(_, _, value)
		changes += 1
		picked = value
	end,
}
local services: { [string]: any } = {
	Players = {
		PlayerRemoving = {
			Connect = function(_, run)
				leave = run
			end,
		},
	},
	ReplicatedStorage = { Shared = { WeaponPick = "WeaponPick" } },
}
local PickWeapon = luau.load(fs.readFile("src/server/Remotes/PickWeapon.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		require = function()
			return WeaponPick
		end,
		os = {
			clock = function()
				return now
			end,
		},
		task = {
			delay = function(seconds: number, run: () -> ())
				table.insert(waiting, { at = now + seconds, run = run })
			end,
		},
		Instance = {
			new = function()
				return {
					OnServerEvent = {
						Connect = function(_, run)
							send = run
						end,
					},
				}
			end,
		},
	},
})()
PickWeapon.start(function()
	return mech
end)

local player = {}
send(player, "MachineGun")
assert(picked == "MachineGun", "A pick counts at once")
send(player, "Flak")
pass(0.5)
assert(picked == "Flak", `The second of two quick picks is lost: the mech fires {picked}`)

pass(1)
changes = 0
for turn = 1, 1000 do
	send(player, if turn % 2 == 0 then "Cannon" else "Flak")
	pass(0.001)
end
pass(0.5)
assert(picked == "Cannon", "The last pick of a flood wins")
assert(changes <= 15, `A second of picks changed the mech {changes} times`)

-- What isn't a kind of the mech changes nothing, and a player who has left is forgotten.
pass(1)
send(player, "Railgun")
pass(0.5)
send(player, 5)
send(player, string.rep("x", 1000))
assert(picked == "Cannon", "Only a kind the mech carries can be picked")
pass(1)
send(player, "MachineGun")
send(player, "Flak")
leave(player)
pass(0.5)
assert(picked == "MachineGun", "A pick of a player who left still counted")
print("ok: the last weapon pick wins")

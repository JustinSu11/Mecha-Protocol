--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local GameConfig = require(ReplicatedStorage.Shared.GameConfig)
print(`{GameConfig.GameName} server started`)

-- Before anyone can open a crate.
if workspace:GetAttribute("HoldPartsWithoutModel") == true then
	local HeldParts = require(ReplicatedStorage.Shared.HeldParts)
	local PartBlock = require(ReplicatedStorage.Shared.PartBlock)
	workspace:SetAttribute("HeldParts", HeldParts.write(PartBlock.hasModel))
end

require(script.Parent.PlayerData).start()
-- In every place and before anything else, because Roblox counts purchases that nothing answers as handed out.
require(script.Parent.LimitedShop).start()
require(script.Parent.Receipts).start()
require(script.Parent.RandomItemPolicy).start()
require(script.Parent.PlayTime).start()
require(script.Parent.FriendsHere).start()
require(script.Parent.Remotes.Active).start()
require(script.Parent.Gifts).start()
require(script.Parent.Remotes.Hangar).start()
require(script.Parent.Remotes.Tablet).start()
require(script.Parent.WeeklyPayout).start()
require(script.Parent.PilotTag).start()
require(script.Parent.ClanHall).start()
require(script.Parent.Remotes.Clan).start()
require(script.Parent.Remotes.Stats).start()
require(script.Parent.Remotes.SquadInvite).start()

local yard = workspace:FindFirstChild("SoloYard")
if yard and yard:IsA("Model") and yard:FindFirstChild("SpawnPoints") then
	local isStudio = game:GetService("RunService"):IsStudio()
	-- Set this attribute on Workspace to drive a mech instead of running matches.
	-- Its value is how many extra mechs walk around, so 0 is just yours.
	local mechTest = workspace:GetAttribute("MechTest")
	local MapPieces = require(script.Parent.MapPieces)
	local Dome = require(script.Parent.Dome)
	if isStudio and typeof(mechTest) == "number" then
		MapPieces.place(yard)
		Dome.build(yard)
		require(script.Parent.MechTest).run(yard, mechTest)
	else
		local LevelMap = require(script.Parent.LevelMap)
		local name = LevelMap.level()
		LevelMap.load(yard, name)
		MapPieces.place(yard)
		Dome.build(yard)
		local level = GameConfig.Levels[name]
		require(script.Parent.Squads).start(level.squadSize)
		require(script.Parent.Funnels).start(name)
		require(script.Parent.Remotes.Track).start()
		local Docks = require(script.Parent.Docks)
		Docks.start(yard)
		require(script.Parent.DockAccess).start(yard)
		require(script.Parent.Practice).start(yard, Docks.piloted)
		require(script.Parent.Spectators).start(yard)
		require(script.Parent.Elevator).start(yard, name)
		require(script.Parent.Remotes.QuickTravel).start(yard)
		require(script.Parent.Remotes.ElevatorPanel).start()
		require(script.Parent.Remotes.Watch).start()
		require(script.Parent.Remotes.Downtime).start()
		require(script.Parent.Remotes.SquadSign).start()
		require(script.Parent.Remotes.Admin).start()
		require(script.Parent.Remotes.CrateOpening).start()
		require(script.Parent.Remotes.ForbiddenMark).start()
		require(script.Parent.Alerts).start()
		require(script.Parent.Remotes.FuseParts).start()
		require(script.Parent.Remotes.PartStore).start()
		require(script.Parent.Remotes.MarketStall).start()
		require(script.Parent.Remotes.WearTitle).start()
		require(script.Parent.Remotes.WearLook).start()
		require(script.Parent.Remotes.OrderEmotes).start()
		require(script.Parent.Remotes.RobuxShop).start()
		require(script.Parent.Remotes.Rig).start()
		require(script.Parent.Remotes.Mend).start()
		require(script.Parent.Remotes.Skate).start(Docks.piloted)
		require(script.Parent.Remotes.Thrust).start(Docks.piloted)
		require(script.Parent.Remotes.Crouch).start(Docks.piloted)
		require(script.Parent.Remotes.Ability).start(Docks.piloted)
		require(script.Parent.Remotes.Fire).start(Docks.piloted)
		require(script.Parent.Remotes.PickWeapon).start(Docks.piloted)
		require(script.Parent.FirstFight).start(yard)
		require(script.Parent.Remotes.SkipFirstFight).start()
		require(script.Parent.PilotSync).start(Docks.piloted, require(script.Parent.BotPilots).list)
		-- One squad is enough in Studio, so a person can playtest alone.
		require(script.Parent.Match).run(yard, if isStudio then 1 else level.minReadySquads, level.squadSize)
	end
end

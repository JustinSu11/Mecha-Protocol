-- Test only, never part of the game. Puts a parked mech into every dock, once small and once 33 cubes, and lets the player's
-- device measure how fast it draws the hangar with them (client.luau).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Server = script.Parent.Server
local Builds = require(ReplicatedStorage.RingTrial.builds)
local Docks = require(Server.Docks)
local MechAssembly = require(Server.MechAssembly)

local mode = workspace:GetAttribute("RingTrial")
local function say(text)
	print("RINGTEST " .. text)
end
local mechs = workspace:WaitForChild("Mechs", 120)
local player = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
repeat
	task.wait(0.5)
until Docks.homeOf(player) and Docks.isDocked(player)
task.wait(5)
local docks = workspace.SoloYard.HangarRing.Docks
local own, near = nil, math.huge
for _, dock in docks:GetChildren() do
	local far = (dock.MechSpot.Position - Docks.homeOf(player)).Magnitude
	if far < near then
		own, near = dock, far
	end
end
say(`{mode}: the player's dock is {own.Name}`)

local measured = Instance.new("RemoteFunction")
measured.Name = "RingMeasure"
measured.Parent = ReplicatedStorage.RingTrial

local function fill(kinds)
	for index, dock in docks:GetChildren() do
		local spot = dock.MechSpot
		if dock == own or #kinds == 0 then
			continue
		end
		local mech = MechAssembly.create(
			Builds[kinds[(index - 1) % #kinds + 1]],
			spot.CFrame * CFrame.new(0, spot.Size.Y / 2, 0)
		)
		mech.Name = "Parked" .. index
		mech.PrimaryPart.Anchored = true
		mech.Parent = mechs
		mech:SetAttribute("RingParked", true)
		task.wait()
	end
end
local function empty()
	for _, mech in mechs:GetChildren() do
		if mech:GetAttribute("RingParked") then
			mech:Destroy()
		end
	end
end
-- The old docks only fit small mechs.
local rounds = { { "empty", {} }, { "small", { "small" } } }
if mode == "new" then
	table.insert(rounds, { "giant", { "giant", "lopsided" } })
	table.insert(rounds, { "empty again", {} })
end
for _, round in rounds do
	empty()
	local ok, problem = pcall(fill, round[2])
	if not ok then
		say(`FAIL {round[1]}: {problem}`)
	end
	task.wait(8)
	local answered, text = pcall(function()
		return measured:InvokeClient(player, round[1], own)
	end)
	if not answered then
		say(`FAIL {round[1]}: {text}`)
	end
end
empty()
say("RESULT done")

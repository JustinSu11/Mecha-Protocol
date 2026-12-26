--!strict
-- For a local copy only. `workspace:SetAttribute("QuickCrates", "all")` opens the crates of `ROUND` one after another,
-- "others" the ones of `OTHERS`, and
-- `"Kingpin ForbiddenRailgun"` opens one. It prints lines that start with QUICK.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local player = Players.LocalPlayer
local Client = player:WaitForChild("PlayerScripts"):WaitForChild("Client")
local Bursts = require(Client:WaitForChild("Bursts")) :: any
local CrateScene = require(Client:WaitForChild("CrateScene")) :: any

local ROUND = {
	{ "Rustbox", "JunkCannon" },
	{ "Lockbox", "MilitaryCannon" },
	{ "Doomsday", "ColossusBlade" },
	{ "Kingpin", "ForbiddenRailgun" },
}
-- The two that the first recordings left out, and the best part of the plainest crates.
local OTHERS = {
	{ "Warden", "SiegeRailgun" },
	{ "Warden", "WarlordRailgun" },
	{ "Contraband", "WarlordRailgun" },
	{ "Contraband", "ForbiddenRailgun" },
	{ "Rustbox", "StreetCannon" },
}

local function open(id: string, best: string)
	local gaps: { number } = {}
	local last = os.clock()
	local began = last
	local watch = RunService.RenderStepped:Connect(function()
		local now = os.clock()
		table.insert(gaps, now - last)
		last = now
	end)
	local ok, problem = pcall(CrateScene.play, id, best)
	watch:Disconnect()
	local seconds = os.clock() - began
	table.sort(gaps)
	local worst, late = 0, 0
	for _, gap in gaps do
		worst = math.max(worst, gap)
		late += if gap > 0.02 then 1 else 0
	end
	print(
		`QUICK {id} {best}: ok {ok} {if ok then "" else tostring(problem)}, {math.round(seconds * 100) / 100} s, {#gaps} frames, `
			.. `{late} over 20 ms, slowest {math.round(worst * 1000)} ms`
	)
	local left = {}
	for _, thing in workspace:GetChildren() do
		if string.find(thing.Name, "Crate") then
			table.insert(left, thing.Name)
		end
	end
	for _, thing in workspace.Terrain:GetChildren() do
		if string.find(thing.Name, "Crate") then
			table.insert(left, `Terrain.{thing.Name}`)
		end
	end
	local camera = workspace.CurrentCamera
	print(
		`QUICK left behind: {#left} {table.concat(left, " ", 1, math.min(#left, 5))}, camera {camera and camera.CameraType.Name}`
	)
end

local isBusy = false
local function run(what: string)
	if isBusy then
		return
	end
	isBusy = true
	Bursts.preload()
	task.wait(2)
	print("QUICK starts:", what)
	local rounds = { all = ROUND, others = OTHERS }
	if rounds[what] then
		for _, pair in rounds[what] do
			open(pair[1], pair[2])
			task.wait(1.5)
		end
	else
		local id, best = string.match(what, "^(%S+) (%S+)$")
		if id and best then
			open(id, best)
		end
	end
	print("QUICK done")
	isBusy = false
end
workspace:GetAttributeChangedSignal("QuickCrates"):Connect(function()
	local what = workspace:GetAttribute("QuickCrates")
	if type(what) == "string" and what ~= "" then
		run(what)
	end
end)
print("QUICK ready")

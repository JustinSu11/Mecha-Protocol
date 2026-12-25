--!strict
-- For a local copy only. It prints a line that starts with FRAMES every 10 seconds: how many frames a second this screen
-- draws, how long its slowest frames take, and how much there is, so that what a match leaves behind shows.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")
local state = ReplicatedStorage:WaitForChild("MatchState")
local mechs = workspace:WaitForChild("Mechs")
local frames: { number } = {}
RunService.RenderStepped:Connect(function(seconds: number)
	table.insert(frames, seconds)
end)
while true do
	task.wait(10)
	local taken = frames
	frames = {}
	table.sort(taken)
	local sum = 0
	for _, seconds in taken do
		sum += seconds
	end
	local player = Players.LocalPlayer
	local mech = mechs:FindFirstChild(tostring(player.UserId))
	local where = if mech and mech:GetAttribute("InMatch") == true
		then "in the match"
		elseif player:GetAttribute("Watching") ~= nil then "watching"
		elseif mech and mech:GetAttribute("Piloted") == true then "in the mech"
		else "elsewhere"
	print(
		"FRAMES",
		`{state:GetAttribute("Phase")}, {where}: {math.round(#taken / math.max(sum, 0.001))} a second,`,
		`slowest 1% {math.round((taken[math.max(1, math.ceil(#taken * 0.99))] or 0) * 1000)} ms,`,
		`longest {math.round((taken[#taken] or 0) * 1000)} ms,`,
		`{#mechs:GetChildren()} mechs here, {Stats.InstanceCount} things, {math.round(Stats:GetTotalMemoryUsageMb())} MB,`,
		`{math.round(gcinfo() / 1024)} MB of scripts`
	)
end

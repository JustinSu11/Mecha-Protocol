--!strict
-- For a local copy only. It prints a line that starts with STEPS each time the match goes on to its next phase: how long the
-- server's slowest steps took in the phase before, and how much there is, so that what a match leaves behind shows.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")
local state = ReplicatedStorage:WaitForChild("MatchState")
local steps: { number } = {}
local phase, began = state:GetAttribute("Phase"), os.clock()
RunService.Heartbeat:Connect(function(seconds: number)
	table.insert(steps, seconds)
	local now = state:GetAttribute("Phase")
	if now == phase then
		return
	end
	local taken = steps
	steps = {}
	table.sort(taken)
	print(
		"STEPS",
		`{phase} took {math.round(os.clock() - began)} s: usual step {math.round(taken[math.ceil(#taken / 2)] * 1000)} ms,`,
		`slowest 1% {math.round(taken[math.ceil(#taken * 0.99)] * 1000)} ms, longest {math.round(taken[#taken] * 1000)} ms,`,
		`{Stats.InstanceCount} things, {math.round(gcinfo() / 1024)} MB of scripts`
	)
	phase, began = now, os.clock()
end)
print("STEPS ready")

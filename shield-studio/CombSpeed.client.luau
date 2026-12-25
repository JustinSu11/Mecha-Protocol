--!strict
-- For a local copy only. What the honeycombs of the shields cost on this screen. Set the attribute CombSpeed on Workspace
-- (client) to a number of rounds: in each one the honeycombs are off for 10 seconds and on for 10, in turns. Without it
-- they are always on. The attribute CombOff on Workspace (client) turns them off by hand.
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats") :: any
local Client = script.Parent:WaitForChild("Client")
local Honeycombs = require(Client:WaitForChild("Honeycombs")) :: any
local touch, shatter = Honeycombs.touch, Honeycombs.shatter
local spent, touches, breaks = 0, 0, 0

local function isOff(): boolean
	return workspace:GetAttribute("CombOff") == true
end
Honeycombs.touch = function(...: any)
	if isOff() then
		return
	end
	touches += 1
	local start = os.clock()
	touch(...)
	spent += os.clock() - start
end
Honeycombs.shatter = function(mech: Instance, bubble: BasePart, ...: any)
	if isOff() then
		bubble:Destroy()
		return
	end
	breaks += 1
	local start = os.clock()
	shatter(mech, bubble, ...)
	spent += os.clock() - start
end

-- How many tiles there are right now.
local function tiles(): number
	local count = 0
	for _, item in workspace:GetChildren() do
		count += if item.Name == "ShieldTile" and (item :: any).Transparency < 1 then 1 else 0
	end
	return count
end

local seconds: { number } = {}
local costs = { "RenderCPUFrameTime", "RenderGPUFrameTime", "FrameTime", "SceneDrawcallCount" }
local sums: { [string]: number } = {}
RunService.PreRender:Connect(function(passed)
	table.insert(seconds, passed)
end)
RunService.Heartbeat:Connect(function()
	for _, name in costs do
		sums[name] = (sums[name] or 0) + Stats[name]
	end
	sums.count = (sums.count or 0) + 1
end)

local function measure(length: number): (string, number)
	table.clear(seconds)
	table.clear(sums)
	spent, touches, breaks = 0, 0, 0
	local most = 0
	local finish = os.clock() + length
	while os.clock() < finish do
		most = math.max(most, tiles())
		task.wait(0.1)
	end
	local all = table.clone(seconds)
	table.sort(all)
	local total = 0
	for _, one in all do
		total += one
	end
	local parts = {}
	for _, name in costs do
		table.insert(parts, string.format("%s %.5f", name, (sums[name] or 0) / math.max(sums.count or 1, 1)))
	end
	return string.format(
		"%.2f ms a picture (%.1f FPS), slowest 1%% %.1f ms, at most %d tiles, %d hits, %d breaks, %.3f ms a picture to start them, %s",
		total * 1000 / math.max(#all, 1),
		#all / math.max(total, 0.001),
		(all[math.max(1, math.ceil(#all * 0.99))] or 0) * 1000,
		most,
		touches,
		breaks,
		spent * 1000 / math.max(#all, 1),
		table.concat(parts, ", ")
	),
		most
end

local isRunning = false
workspace:GetAttributeChangedSignal("CombSpeed"):Connect(function()
	local rounds = workspace:GetAttribute("CombSpeed")
	if typeof(rounds) ~= "number" or rounds < 1 or isRunning then
		return
	end
	isRunning = true
	for round = 1, rounds do
		-- A new order in each round, so that whatever gets slower over time doesn't count against one of them.
		for _, off in if round % 2 == 1 then { true, false } else { false, true } do
			workspace:SetAttribute("CombOff", off)
			-- Every bubble is made again, plain without the honeycomb and new with it.
			for _, hides in { true, false } do
				for _, mech in workspace:WaitForChild("Mechs"):GetChildren() do
					mech:SetAttribute("Cloaked", if hides then true else nil)
				end
				task.wait(0.2)
			end
			task.wait(2)
			local result, most = measure(10)
			print(`COMBSPEED round {round}, honeycombs {if off then "off" else "on"}: {result}`)
			if not off and most == 0 then
				-- Seen on 2026-12-25: the fight was farther away than 1,500 studs, where nobody sees the hits of others.
				warn(
					"COMBSPEED PROBLEM: no hexagon showed, so this round says nothing. Move the camera closer to the fight."
				)
			end
		end
	end
	workspace:SetAttribute("CombOff", nil)
	isRunning = false
	print("COMBSPEED done")
end)
print("COMBSPEED ready")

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

-- The worst case, the same each time: CombWall on Workspace (client) puts that many extra shields into the view as it is
-- now, 180 to 900 studs away. In turns there are none, the plain old ones, the new ones, new ones that are hit twice a
-- second each, and such ones of which two a second break and come back.
local Bursts = require(Client:WaitForChild("Bursts")) :: any
local WIDE = 110
type Extra = { mech: Model, root: Part, bubble: BasePart?, at: CFrame }

local function wall(count: number, stage: string): string
	local camera = workspace.CurrentCamera
	local extras: { Extra } = {}
	local random = Random.new(7)
	local function fill(extra: Extra)
		local bubble = (_G :: any).CombBubble(extra.root, extra.at, WIDE)
		local lines = bubble:FindFirstChild("Lines")
		if lines then
			local away = (bubble.Position - camera.CFrame.Position).Magnitude
			lines.Transparency = math.clamp((away - 400) / 250, 0, 1)
		end
		extra.bubble = bubble
	end
	workspace:SetAttribute("CombOff", if stage == "old" then true else nil)
	if stage ~= "none" then
		for i = 1, count do
			local column, row = (i - 1) % 8, (i - 1) // 8
			local rows = math.ceil(count / 8)
			local x, y = (column + 0.5) / 8, (row + 0.5) / rows
			local ray = camera:ViewportPointToRay(camera.ViewportSize.X * x, camera.ViewportSize.Y * y)
			local mech, root = Instance.new("Model"), Instance.new("Part")
			root.Size, root.Transparency, root.Anchored = Vector3.one, 1, true
			root.CanCollide, root.CanQuery, root.CanTouch = false, false, false
			root.CFrame = CFrame.new(ray.Origin + ray.Direction * (180 + (i * 137) % 720))
			root.Parent = mech
			mech.Name, mech.PrimaryPart = "CombExtra", root
			mech.Parent = workspace
			local extra: Extra = { mech = mech, root = root, bubble = nil, at = root.CFrame }
			fill(extra)
			table.insert(extras, extra)
		end
	end
	local hitDebt, breakDebt = 0, 0
	local storm = RunService.Heartbeat:Connect(function(passed)
		if stage ~= "hits" and stage ~= "breaks" then
			return
		end
		hitDebt += passed * count * 2
		while hitDebt >= 1 do
			hitDebt -= 1
			local extra = extras[random:NextInteger(1, #extras)]
			local bubble = extra.bubble
			if bubble then
				local way = ((camera.CFrame.Position - bubble.Position).Unit + random:NextUnitVector() * 0.7).Unit
				local isSmall = random:NextNumber() < 0.7
				local at = bubble.Position + way * WIDE / 2
				Bursts.play("Ripple", Bursts.facing(at, way), if isSmall then 0.55 else 1, { on = bubble })
				Honeycombs.touch(bubble, way, if isSmall then 0.13 else 0.3)
			end
		end
		breakDebt += if stage == "breaks" then passed * 2 else 0
		while breakDebt >= 1 do
			breakDebt -= 1
			local extra = extras[random:NextInteger(1, #extras)]
			local bubble = extra.bubble
			if bubble then
				extra.bubble = nil
				Honeycombs.shatter(extra.mech, bubble, random:NextUnitVector())
				task.delay(2, function()
					if extra.mech.Parent then
						fill(extra)
					end
				end)
			end
		end
	end)
	task.wait(2)
	local result = measure(7)
	storm:Disconnect()
	for _, extra in extras do
		extra.mech:Destroy()
		if extra.bubble then
			extra.bubble:Destroy()
		end
	end
	workspace:SetAttribute("CombOff", nil)
	task.wait(2.2)
	return result
end

workspace:GetAttributeChangedSignal("CombWall"):Connect(function()
	local count = workspace:GetAttribute("CombWall")
	if typeof(count) ~= "number" or count < 1 or isRunning then
		return
	end
	isRunning = true
	local stages = { "none", "old", "new", "hits", "breaks" }
	for round = 1, 2 do
		for i = 1, #stages do
			local stage = stages[if round == 1 then i else #stages + 1 - i]
			print(`COMBWALL {count} extra shields, round {round}, {stage}: {wall(count, stage)}`)
		end
	end
	isRunning = false
	workspace:SetAttribute("CombWall", nil)
	print("COMBWALL done")
end)
print("COMBSPEED ready")

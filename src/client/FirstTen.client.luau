--!strict
-- TEST ONLY, never for dev: writes down what a new player has in front of them in their first seconds, and can play
-- like one. Workspace attribute `Beginner`: nothing = hands off, "walk" = holds W from second 2 until the guns work, then
-- clicks, "click" = only clicks from second 2 on.
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")

local asked = workspace:GetAttribute("Lasts")
local LASTS = if type(asked) == "number" then asked else 40
local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local began: number = os.clock()

local function mechOf(name: string): Model?
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(name)
	return if mech and mech:IsA("Model") then mech else nil
end

local function blocks(mech: Model?): number
	local count = 0
	for _, block in if mech then mech:GetChildren() else {} do
		if block:IsA("BasePart") and block:GetAttribute("Index") ~= nil then
			count += 1
		end
	end
	return count
end

-- How tall the target is on the screen in percent, where its middle is, and whether something hides it.
local function look(own: Model?, target: Model): (number, string, boolean)
	local camera = workspace.CurrentCamera
	local box, size = target:GetBoundingBox()
	local top = camera:WorldToViewportPoint(box.Position + Vector3.yAxis * size.Y / 2)
	local low = camera:WorldToViewportPoint(box.Position - Vector3.yAxis * size.Y / 2)
	local middle = camera:WorldToViewportPoint(box.Position)
	local screen = camera.ViewportSize
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local skip: { Instance } = { target }
	if own then
		table.insert(skip, own)
	end
	if player.Character then
		table.insert(skip, player.Character)
	end
	params.FilterDescendantsInstances = skip
	local from = camera.CFrame.Position
	local isHidden = workspace:Raycast(from, box.Position - from, params) ~= nil
	local tall = if middle.Z > 0 then math.abs(low.Y - top.Y) / screen.Y * 100 else 0
	return tall, string.format("%.2f,%.2f", middle.X / screen.X, middle.Y / screen.Y), isHidden
end

while playerGui:FindFirstChild("JoinScreen") == nil and os.clock() - began < 3 do
	task.wait()
end
while playerGui:FindFirstChild("JoinScreen") ~= nil do
	task.wait()
end
local zero: number = os.clock()
print(string.format("TEN screen gone %.1f s after the client started", zero - began))

local seen: { [string]: boolean } = {}
local function once(name: string, isTrue: boolean)
	if isTrue and not seen[name] then
		seen[name] = true
		print(string.format("TEN FIRST %s at %.1f s", name, os.clock() - zero))
	end
end

task.spawn(function()
	local plan = workspace:GetAttribute("Beginner")
	if plan ~= "walk" and plan ~= "click" then
		return
	end
	task.wait(2)
	local input: any = UserInputService:CreateVirtualInput()
	input.ScreenInsets = Enum.ScreenInsets.None
	if plan == "walk" then
		input:SendKey(true, Enum.KeyCode.W, false)
		while os.clock() - zero < LASTS do
			local own = mechOf(tostring(player.UserId))
			if own and own:GetAttribute("Armed") == true then
				break
			end
			task.wait()
		end
		input:SendKey(false, Enum.KeyCode.W, false)
	end
	print(string.format("TEN starts to click at %.1f s", os.clock() - zero))
	while os.clock() - zero < LASTS and player:GetAttribute("Guide") ~= "Crate" do
		local middle = workspace.CurrentCamera.ViewportSize / 2
		input:SendMouseButton(middle, Enum.UserInputType.MouseButton1, true)
		task.wait(0.3)
		input:SendMouseButton(middle, Enum.UserInputType.MouseButton1, false)
		task.wait(0.3)
	end
end)

local ownMost: number, targetMost: number, last: number = 0, 0, -1
while os.clock() - zero < LASTS do
	local now = os.clock() - zero
	local id = player.UserId
	local own, target = mechOf(tostring(id)), mechOf(`Target{id}`)
	local isPiloting = own ~= nil and own:GetAttribute("Piloted") == true
	local ownNow, targetNow = blocks(own), blocks(target)
	ownMost, targetMost = math.max(ownMost, ownNow), math.max(targetMost, targetNow)
	once("in the mech", isPiloting)
	once("guns work", own ~= nil and own:GetAttribute("Armed") == true)
	once("own part lost", isPiloting and ownNow < ownMost)
	once("target part lost", target ~= nil and targetNow < targetMost)
	once("target destroyed", player:GetAttribute("Guide") == "Crate")
	local tall, at, isHidden = 0, "-", false
	if own and target then
		tall, at, isHidden = look(own, target)
		once("target over 10% of the screen and in sight", tall >= 10 and not isHidden)
	end
	if now - last >= 0.5 then
		last = now
		local away = if own and target then (own:GetPivot().Position - target:GetPivot().Position).Magnitude else 0
		print(
			string.format(
				"TEN %4.1f s stage=%s target %.1f%% at %s %s away=%d own=%d/%d target=%d/%d",
				now,
				tostring(player:GetAttribute("Guide")),
				tall,
				at,
				if isHidden then "HIDDEN" else "in sight",
				away,
				ownNow,
				ownMost,
				targetNow,
				targetMost
			)
		)
	end
	task.wait()
end
print("TEN done")

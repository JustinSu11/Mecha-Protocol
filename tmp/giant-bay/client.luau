-- Test only, never part of the game. Shows the dock's meshes on this device, walks the stairs, the bridge and the lift by
-- itself, and shows the views for the pictures: set the attribute BayView of the player's PlayerGui to a number of VIEWS.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Trial = ReplicatedStorage:WaitForChild("BayTrial")
local DockPlan = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("DockPlan"))
local player = Players.LocalPlayer
if not workspace:GetAttribute("BayTrial") then
	return
end
local function say(text)
	print("BAYTEST " .. text)
end
local V = Vector3.new
local dock = workspace:WaitForChild("SoloYard"):WaitForChild("HangarRing"):WaitForChild("Docks"):WaitForChild("Dock22")
local ground = dock:WaitForChild("MechSpot").CFrame

local ok, meshes = pcall(function()
	return (require(Trial:WaitForChild("meshes"))(Trial:WaitForChild("Jobs")))
end)
if not ok then
	say(`FAIL the meshes: {meshes}`)
end
local seen, shown = {}, 0
local function dress(part)
	local mesh = ok and part:IsA("MeshPart") and not seen[part] and part:GetAttribute("DockPiece")
	local source = mesh and meshes[string.gsub(if part.Name == "Clamp" then "DockClamp Glow" else part.Name, " ", ".")]
	if source then
		seen[part] = true
		local size = part.Size
		part:ApplyMesh(source)
		part.Size = size
		shown += 1
	end
end
dock.DescendantAdded:Connect(dress)
for _, part in dock:GetDescendants() do
	dress(part)
end
say(`{shown} pieces of the dock have their mesh`)

-- Where the camera stands and what it looks at, in the dock's axes.
local VIEWS = {
	{ V(250, 60, -640), V(-20, 150, 0) }, -- from the lane, the whole dock
	{ V(0, 90, -760), V(0, 160, 0) }, -- from the doorway, straight on
	{ V(330, 330, -330), V(-30, 130, 20) }, -- from above
	{ V(178, 230, -150), V(-60, 150, 0) }, -- from the upper walkway
	{ V(-230, 40, -100), V(0, 170, -700) }, -- from the dock to the door
	{ V(203, 12, -240), V(0, 120, 0) }, -- over the pilot's shoulder at the rig
	{ V(-330, 20, -330), V(60, 170, 20) }, -- from the floor, low
}
local gui = player:WaitForChild("PlayerGui")
local view = nil
gui:GetAttributeChangedSignal("BayView"):Connect(function()
	view = VIEWS[gui:GetAttribute("BayView")]
	for _, screen in gui:GetChildren() do
		if screen:IsA("ScreenGui") then
			if view and screen.Enabled then
				screen:SetAttribute("BayHidden", true)
				screen.Enabled = false
			elseif not view and screen:GetAttribute("BayHidden") then
				screen:SetAttribute("BayHidden", nil)
				screen.Enabled = true
			end
		end
	end
	if not view then
		workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
		workspace.CurrentCamera.FieldOfView = 70
	end
end)
RunService:BindToRenderStep("BayView", Enum.RenderPriority.Last.Value + 10, function()
	if view then
		local camera = workspace.CurrentCamera
		camera.CameraType = Enum.CameraType.Scriptable
		camera.FieldOfView = 70
		camera.CFrame = CFrame.lookAt(ground * view[1], ground * view[2])
	end
end)

while not workspace:GetAttribute("BayWalk") do
	task.wait(0.5)
end
task.wait(4)
local character = player.Character or player.CharacterAdded:Wait()
local humanoid, body = character:WaitForChild("Humanoid"), character:WaitForChild("HumanoidRootPart")
local controls = nil
pcall(function()
	controls = require(player.PlayerScripts.PlayerModule):GetControls()
	controls:Disable()
end)
local function here()
	return ground:PointToObjectSpace(body.Position)
end
local function text(at)
	return `{math.round(at.X)}, {math.round(at.Y)}, {math.round(at.Z)}`
end
local function put(at)
	character:PivotTo(CFrame.new(ground * at) * ground.Rotation)
	task.wait(1)
end
-- Walks to a point, and says whether the pilot got there at the right height.
local function walk(label, x, y, z)
	local goal, began = ground * V(x, y, z), os.clock()
	local flat = math.huge
	repeat
		humanoid:MoveTo(goal)
		task.wait(0.1)
		local at = here()
		flat = math.sqrt((at.X - x) ^ 2 + (at.Z - z) ^ 2)
	until flat < 2.5 or os.clock() - began > 40
	local at = here()
	local fine = flat < 2.5 and at.Y > y - 1 and at.Y < y + 8
	if label or not fine then
		say(
			`{if fine then "PASS" else "FAIL"} {label or "on the way"}: at {text(at)}, wanted {x}, {y}, {z}, {math.round(
				os.clock() - began
			)} s`
		)
	end
	return fine
end

local ran, problem = pcall(function()
	-- The stairs, from the floor to the upper walkway.
	put(V(-224, 5, 52))
	local began, low = os.clock(), 0
	for high = 44, DockPlan.HIGH, 36 do
		local middle = (low + high) / 2
		walk(nil, -224, low, 39)
		walk(nil, -224, middle, -5)
		walk(nil, -212, middle, -5)
		walk(nil, -212, high, 39)
		if table.find(DockPlan.LEVELS, high) then
			walk(`stairs to the walkway at {high}`, -178, high, 39)
			walk(nil, -212, high, 39)
		end
		low = high
	end
	say(`the stairs with all three walkways took {math.round(os.clock() - began)} s`)
	-- Over the bridge to the other side.
	local mech = workspace.Mechs:FindFirstChild(tostring(player.UserId))
	say(
		`the mech has {if mech and mech:GetAttribute("Piloted") then "a" else "no"} pilot, the bridge is {if dock:GetAttribute(
				"BridgeClosed"
			)
			then "closed"
			else "open"}`
	)
	walk(nil, -178, DockPlan.HIGH, 39)
	walk("front of the upper walkway", -178, DockPlan.HIGH, -140)
	task.wait(3)
	walk(nil, -178, DockPlan.HIGH, -178)
	walk("middle of the bridge", 0, DockPlan.HIGH, -178)
	walk("other side of the bridge", 178, DockPlan.HIGH, -178)
	walk("behind the mech", 178, DockPlan.HIGH, 178)
	walk(nil, 178, DockPlan.HIGH, DockPlan.LIFT_Z)
	walk("in front of the lift", 192, DockPlan.HIGH, DockPlan.LIFT_Z)
	-- The lift to every stop.
	local at = 4
	local function press(to)
		for _, prompt in dock.LiftStops[tostring(at)]:GetChildren() do
			if
				prompt:IsA("ProximityPrompt")
				and prompt.ActionText
					== ({ "Hangar floor", "Lower walkway", "Middle walkway", "Upper walkway" })[to]
			then
				prompt:InputHoldBegin()
				task.wait(0.2)
				prompt:InputHoldEnd()
				return true
			end
		end
		return false
	end
	press(1) -- The lift is on the floor, so this calls it.
	task.wait(DockPlan.liftTime(1, 4) + 2)
	for _, to in { 1, 2, 3, 4, 1 } do
		if to ~= at then
			walk(nil, DockPlan.LIFT_X, DockPlan.STOPS[at], DockPlan.LIFT_Z)
			local pressed = press(to)
			task.wait(DockPlan.liftTime(at, to) + 2)
			say(`{if pressed then "pressed" else "FAIL no button"}: lift from stop {at} to {to}, now at {text(here())}`)
			at = to
			walk(`out of the lift at stop {to}`, 192, if to == 1 then 0 else DockPlan.LEVELS[to - 1], DockPlan.LIFT_Z)
		end
	end
end)
if not ran then
	say(`FAIL the walk stopped: {problem}`)
end
if controls then
	controls:Enable()
end
say("RESULT done")

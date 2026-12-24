-- Test only, never part of the game. Shows the views for the pictures without the interface. Set the attribute ArenaView
-- of Workspace on the server: "small-out", "small-in", "small-top", "giant-out", "giant-in", "giant-top", "lopsided-out",
-- or a number from 1 to 10 for a wreck site from cockpit height. nil gives the player's own view back.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
if not workspace:GetAttribute("ArenaTrial") then
	return
end
local V = Vector3.new
local VIEWS = {
	out = { V(330, 105, -620), V(0, 60, 0) },
	["in"] = { V(0, 95, 60), V(0, 100, -300) },
	top = { V(420, 520, -560), V(0, 40, 0) },
}
local gui = Players.LocalPlayer:WaitForChild("PlayerGui")
local from, at
local function show()
	local view = workspace:GetAttribute("ArenaView")
	from, at = nil, nil
	if typeof(view) == "string" then
		local who, way = string.match(view, "^(%w+)-(%w+)$")
		local stage = workspace:WaitForChild("ArenaStage", 10)
		local ground = stage and who and stage:GetAttribute(who)
		if ground and VIEWS[way] then
			from, at = ground * VIEWS[way][1], ground * VIEWS[way][2]
			if who == "giant" and way == "in" then
				from, at = ground * V(0, 260, 60), ground * V(0, 250, -300)
			end
		end
	elseif typeof(view) == "number" then
		local site =
			workspace.SoloYard.Arena:WaitForChild("ModuleSlots"):WaitForChild(string.format("Slot%02d", view), 10)
		local out = -V(site.Position.X, 0, site.Position.Z).Unit * 560
		from, at = site.Position + out + V(0, 110, 0), site.Position + V(0, 100, 0)
	end
	for _, screen in gui:GetChildren() do
		if screen:IsA("ScreenGui") then
			if from and screen.Enabled then
				screen:SetAttribute("ArenaHidden", true)
				screen.Enabled = false
			elseif not from and screen:GetAttribute("ArenaHidden") then
				screen:SetAttribute("ArenaHidden", nil)
				screen.Enabled = true
			end
		end
	end
	if not from then
		workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
		workspace.CurrentCamera.FieldOfView = 70
	end
end
workspace:GetAttributeChangedSignal("ArenaView"):Connect(show)
RunService:BindToRenderStep("ArenaView", Enum.RenderPriority.Last.Value + 10, function()
	if from then
		local camera = workspace.CurrentCamera
		camera.CameraType = Enum.CameraType.Scriptable
		camera.FieldOfView = 60
		camera.CFrame = CFrame.lookAt(from, at)
		camera.Focus = CFrame.new(at)
	end
end)

-- Test only, never part of the game. Moves the legs and shows the views for the pictures without the interface. Set the
-- attribute ArenaView of Workspace on the server: "over", "low", "giant", "gully", "road", "flats", "ring", "pit", "air",
-- a number from 1 to 10 for a wreck site, or "Bot5" to look over a bot's shoulder.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
if not workspace:GetAttribute("ArenaTrial") then
	return
end
for _, name in { "Walk", "Turrets", "Hits", "LightSkins" } do
	task.spawn(function()
		local ok, problem = pcall(function()
			require(script.Parent:WaitForChild("Client"):WaitForChild(name)).start()
		end)
		if not ok then
			print("ARENATEST the client can't start", name, problem)
		end
	end)
end
RunService:BindToRenderStep("ArenaView", Enum.RenderPriority.Last.Value + 10, function()
	local from, at = workspace:GetAttribute("ViewFrom"), workspace:GetAttribute("ViewAt")
	if not from then
		return
	end
	for _, screen in Players.LocalPlayer.PlayerGui:GetChildren() do
		if screen:IsA("ScreenGui") then
			screen.Enabled = false
		end
	end
	local camera = workspace.CurrentCamera
	local size = camera.ViewportSize
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView =
		math.deg(2 * math.atan(math.tan(math.rad(workspace:GetAttribute("ViewWide") / 2)) * size.Y / size.X))
	camera.CFrame = CFrame.lookAt(from, at)
	camera.Focus = CFrame.new(at)
end)
-- How far the player's side has the wrecks and the ground, in the view that shows now.
task.spawn(function()
	while task.wait(5) do
		local from = workspace:GetAttribute("ViewFrom")
		if from then
			local count, farthest = 0, 0
			for _, part in workspace.SoloYard.Arena:GetDescendants() do
				if part:IsA("MeshPart") then
					count += 1
					farthest = math.max(farthest, (part.Position - from).Magnitude)
				end
			end
			print(`ARENATEST the player's side has {count} meshes, the farthest {math.round(farthest)} studs off`)
		end
	end
end)

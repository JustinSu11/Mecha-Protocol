--!nonstrict
-- LOCAL COPY ONLY. Draws single moments of the crate film, so they can be photographed one by one.
-- Client attributes on workspace: FilmCrate, FilmPart start a film. FilmAt (seconds) draws that moment. FilmReady answers with the same number.
-- FilmPart = "" ends it.
local Players = game:GetService("Players")
local Run = game:GetService("RunService")
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local CrateFilm = require(Shared:WaitForChild("CrateFilm"))
local Parts = require(Shared:WaitForChild("Parts"))
local CrateShow = require(script.Parent:WaitForChild("CrateShow"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local player = Players.LocalPlayer
local film, now, shots = nil, 0, nil
local function hide(on)
	local mech = workspace.Mechs:FindFirstChild(tostring(player.UserId))
	for _, piece in mech and mech:GetDescendants() or {} do
		if piece:IsA("BasePart") then
			piece.LocalTransparencyModifier = if on then 1 else 0
		end
	end
end
local function stop()
	if film then
		film.destroy()
		film = nil
		hide(false)
		workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
	end
end
workspace:GetAttributeChangedSignal("FilmPart"):Connect(function()
	stop()
	local best, id = workspace:GetAttribute("FilmPart"), workspace:GetAttribute("FilmCrate") or "Kingpin"
	if not Parts.list[best] then
		return
	end
	local mech = workspace.Mechs:WaitForChild(tostring(player.UserId))
	local box, size = mech:GetBoundingBox()
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { mech, player.Character }
	local hit = workspace:Raycast(box.Position, -Vector3.yAxis * (size.Y / 2 + 20), params)
	local floor = hit.Position
	local middle = workspace.SoloYard:GetAttribute("Middle")
	local front = ((middle - floor) * Vector3.new(1, 0, 1)).Unit
	shots = CrateFilm.shots(Parts.list[best].grade)
	workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable
	game:GetService("ProximityPromptService").Enabled = false
	hide(true)
	local ok, made = xpcall(CrateShow.build, debug.traceback, "CrateScene", workspace.CurrentCamera, CFrame.lookAlong(floor, front), id, best, shots)
	if not ok then
		warn("FILM failed", made)
		return
	end
	film, now = made, 0
	film.gui.Parent = player.PlayerGui
	film.skipWords.Text = "TAP ANYWHERE TO SKIP"
	print("FILM ready", best, "seconds", CrateFilm.length(Parts.list[best].grade), "floor", floor, "front", front)
	workspace:SetAttribute("FilmLength", CrateFilm.length(Parts.list[best].grade))
end)
-- Particles go as fast as the pictures do.
workspace:GetAttributeChangedSignal("FilmAt"):Connect(function()
	now = workspace:GetAttribute("FilmAt")
	if film then
		local ok, problem = xpcall(film.draw, debug.traceback, now)
		if not ok then
			warn("FILM failed at", now, problem)
		end
	end
	Run.PreRender:Wait()
	Run.PreRender:Wait()
	workspace:SetAttribute("FilmReady", now)
end)
Run:BindToRenderStep("FilmTest", Enum.RenderPriority.Last.Value, function()
	if film then
		workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable
		pcall(film.draw, now)
	end
end)
-- The real thing, start to end.
workspace:GetAttributeChangedSignal("FilmPlay"):Connect(function()
	local best = workspace:GetAttribute("FilmPlay")
	if Parts.list[best] then
		local started = os.clock()
		CrateScene.play(workspace:GetAttribute("FilmCrate") or "Kingpin", best)
		print("FILM played", best, os.clock() - started, "left", workspace:FindFirstChild("CrateScene"), player.PlayerGui:FindFirstChild("CrateScene"), workspace.CurrentCamera.CameraType)
	end
end)
print("FILM loaded")

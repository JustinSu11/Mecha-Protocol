--!strict
-- For a local copy only. It prints lines that start with FILM for each crate film: how long the player waited in the black, the slowest
-- frame of each second, how much memory the pictures take, and what the film left different from before.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Stats = game:GetService("Stats")
local UserInputService = game:GetService("UserInputService")
local screens = Players.LocalPlayer:WaitForChild("PlayerGui")

local LIGHT = {
	"Ambient",
	"OutdoorAmbient",
	"Brightness",
	"ClockTime",
	"GeographicLatitude",
	"ColorShift_Top",
	"EnvironmentDiffuseScale",
	"EnvironmentSpecularScale",
	"ExposureCompensation",
	"FogEnd",
	"FogStart",
	"GlobalShadows",
}
local function look(): { [string]: string }
	local found: { [string]: string } = {}
	for _, name in LIGHT do
		found[name] = tostring((Lighting :: any)[name])
	end
	for _, thing in Lighting:GetChildren() do
		found[`Lighting.{thing.Name}`] = thing.ClassName
	end
	local camera = workspace.CurrentCamera
	found.CameraType, found.FieldOfView = tostring(camera.CameraType), tostring(math.round(camera.FieldOfView))
	local yard = workspace:FindFirstChild("SoloYard")
	local clear, all = 0, 0
	for _, part in if yard then yard:GetDescendants() else {} do
		if part:IsA("BasePart") then
			all += 1
			clear += if part.LocalTransparencyModifier > 0 then 1 else 0
		end
	end
	found.HiddenYardParts, found.YardParts = tostring(clear), tostring(all)
	found.WorldFolders = tostring(#workspace:GetChildren())
	return found
end
local function memory(): number
	return math.round(Stats:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.GraphicsTexture))
end

local before = look()
local last = os.clock()
-- What the world looks like while no film plays, once a second.
task.spawn(function()
	while true do
		if not screens:FindFirstChild("CrateFilm") and not screens:FindFirstChild("CrateScene") then
			before = look()
		end
		task.wait(1)
	end
end)

screens.ChildAdded:Connect(function(gui)
	if gui.Name ~= "CrateFilm" then
		return
	end
	local asked, held = os.clock(), look()
	for name, value in before do
		held[name] = value
	end
	local began: number? = nil
	local most, base = 0, memory()
	print("FILM asked for:", `input {UserInputService.PreferredInput.Name}, pictures {base} MB`)
	local slowest: { number } = {}
	last = os.clock()
	local watch = RunService.RenderStepped:Connect(function()
		local now = os.clock()
		local gap = now - last
		last = now
		local scene = screens:FindFirstChild("CrateScene")
		local black = scene and scene:FindFirstChildOfClass("Frame")
		if not began and black and black.BackgroundTransparency > 0 then
			began = now
			print("FILM plays after", `{math.round((now - asked) * 100) / 100} s, pictures {memory()} MB`)
		end
		if began then
			local second = (now - began) // 1 + 1
			if not slowest[second] then
				most = math.max(most, memory())
			end
			slowest[second] = math.max(slowest[second] or 0, math.round(gap * 1000))
		end
	end)
	gui.Destroying:Wait()
	watch:Disconnect()
	print("FILM over:", if began then `after {math.round((os.clock() - began) * 100) / 100} s` else "it never played")
	print("FILM slowest frame of each second in ms:", table.concat(slowest, " "))
	print("FILM pictures at the most:", `{most} MB, before {base} MB`)
	task.wait(2)
	local same = true
	local now = look()
	for name, value in held do
		if now[name] ~= value then
			same = false
			print("FILM left different:", name, `{value} before, {now[name]} now`)
		end
	end
	for name, value in now do
		if held[name] == nil then
			same = false
			print("FILM left behind:", name, value)
		end
	end
	print("FILM left everything as it was:", same)
	task.wait(20)
	print("FILM pictures 20 s later:", `{memory()} MB`)
end)
print("FILM ready on the client")

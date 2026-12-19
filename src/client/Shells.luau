--!strict
-- Draws lobbed shells in the air, and marks where they will land so that a pilot can walk away in time.
-- Both start when the news of the shot arrives, so the shell lands when the news of its damage does.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Lob = require(Shared:WaitForChild("Lob"))
local Parts = require(Shared:WaitForChild("Parts"))
local Splash = require(Shared:WaitForChild("Splash"))

local Shells = {}

type Shell = {
	body: BasePart,
	-- The mark on the ground, and the ring in it that closes in. Shells that land together share one mark.
	mark: BasePart?,
	ring: Frame?,
	from: Vector3,
	to: Vector3,
	firedAt: number,
	lands: number,
}

-- The same colors as the outlines of mechs.
local FRIENDLY, HOSTILE = Color3.fromRGB(70, 150, 255), Color3.fromRGB(255, 60, 50)
local SHELL_COLOR = Color3.fromRGB(255, 190, 90)
local SHELL_SIZE = Vector3.new(3, 3, 8)
-- How far the mark floats over the ground, and from how far it shows, in studs.
local LIFT, FARTHEST = 1, 1500
-- Shells this close together in studs and seconds share a mark.
local SAME_SPOT, SAME_TIME = 10, 0.3
-- The burst of a plain mortar, for a gun that this device hasn't loaded.
local BURST = 50

local shells: { [Shell]: true } = {}

local function plain(part: Part)
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CastShadow = false
end

-- Whether the gun is on the mech that this player drives or watches, or on a squadmate's.
local function isFriendly(gun: BasePart?): boolean
	local mech, mechs = gun and gun.Parent, workspace:FindFirstChild("Mechs")
	local watching = Players.LocalPlayer:GetAttribute("Watching")
	local name = if typeof(watching) == "string" and watching ~= ""
		then watching
		else tostring(Players.LocalPlayer.UserId)
	local own = mechs and mechs:FindFirstChild(name)
	if not mech or not own then
		return false
	end
	local squad = own:GetAttribute("Squad")
	return mech == own or (squad ~= nil and squad == mech:GetAttribute("Squad"))
end

local function circle(gui: SurfaceGui, color: Color3, thickness: number): Frame
	local frame = Instance.new("Frame")
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.Position = UDim2.fromScale(0.5, 0.5)
	frame.Size = UDim2.fromScale(0.95, 0.95)
	frame.BackgroundTransparency = 1
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = frame
	local line = Instance.new("UIStroke")
	line.Color = color
	line.Thickness = thickness
	line.Parent = frame
	frame.Parent = gui
	return frame
end

-- One ring shows how far the burst reaches, and the other closes in until the shell lands.
local function addMark(ground: RaycastResult, radius: number, color: Color3): (BasePart, Frame?)
	local part = Instance.new("Part")
	plain(part)
	part.Name = "LandingMark"
	part.Transparency = 1
	local up = if math.abs(ground.Normal.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
	part.CFrame = CFrame.lookAlong(ground.Position + ground.Normal * LIFT, ground.Normal, up)
	part.Size = Vector3.new(radius * 2, radius * 2, 0.1)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.CanvasSize = Vector2.new(400, 400)
	gui.LightInfluence = 0
	gui.MaxDistance = FARTHEST
	gui.Parent = part
	circle(gui, color, 8)
	local ring = if GuiService.ReducedMotionEnabled then nil else circle(gui, color, 5)
	part.Parent = workspace
	return part, ring
end

local function isMarked(to: Vector3, landsAt: number): boolean
	for shell in shells do
		local apart = math.abs(shell.firedAt + shell.lands - landsAt)
		if shell.mark and (shell.to - to).Magnitude < SAME_SPOT and apart < SAME_TIME then
			return true
		end
	end
	return false
end

-- What a lobbed shot lands on at `spot`. The server looks the same way.
function Shells.under(spot: Vector3, ignored: { Instance }): RaycastResult?
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignored
	local drop = Vector3.yAxis * Splash.DROP
	return workspace:Raycast(spot + drop, -2 * drop, params)
end

-- Shows a shot that takes `lands` seconds to come down.
function Shells.show(shot: Barrel.Shot, lands: number)
	local camera, mechs = workspace.CurrentCamera, workspace:FindFirstChild("Mechs")
	if not camera or (shot.to - camera.CFrame.Position).Magnitude > FARTHEST then
		return
	end
	-- The mark lies on the ground, also when a mech stands there now.
	local ground = Shells.under(shot.to, if mechs then { mechs } else {})
	local to = if ground then ground.Position else shot.to
	local now = os.clock()
	local mark: BasePart?, ring: Frame? = nil, nil
	if ground and not isMarked(to, now + lands) then
		local part = shot.gun and Parts.list[shot.gun.Name]
		local radius = if part and part.gun then part.gun.splash or BURST else BURST
		mark, ring = addMark(ground, radius, if isFriendly(shot.gun) then FRIENDLY else HOSTILE)
	end
	local body = Instance.new("Part")
	plain(body)
	body.Name = "Shell"
	body.Material = Enum.Material.Neon
	body.Color = SHELL_COLOR
	body.Size = SHELL_SIZE
	body.CFrame = CFrame.new(shot.from)
	body.Parent = workspace
	local shell: Shell = {
		body = body,
		mark = mark,
		ring = ring,
		from = shot.from,
		to = to,
		firedAt = now,
		lands = lands,
	}
	shells[shell] = true
end

function Shells.start()
	RunService.PreRender:Connect(function()
		local now = os.clock()
		for shell in table.clone(shells) do
			local share = (now - shell.firedAt) / shell.lands
			if share >= 1 then
				shells[shell] = nil
				shell.body:Destroy()
				if shell.mark then
					shell.mark:Destroy()
				end
				continue
			end
			local at = Lob.at(shell.from, shell.to, share)
			local way = Lob.at(shell.from, shell.to, math.min(share + 0.01, 1)) - at
			if way.Magnitude > 1e-3 then
				shell.body.CFrame = CFrame.lookAlong(at, way)
			end
			if shell.ring then
				shell.ring.Size = UDim2.fromScale(0.95 * (1 - share), 0.95 * (1 - share))
			end
		end
	end)
end

return Shells

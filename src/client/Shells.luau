--!strict
-- Draws lobbed shells in the air, and marks where they will land so that a pilot can walk away in time.
-- Both start when the news of the shot arrives, so the shell lands when the news of its damage does.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MechSize = require(Shared:WaitForChild("MechSize"))
local Barrel = require(Shared:WaitForChild("Barrel"))
local Lob = require(Shared:WaitForChild("Lob"))
local Parts = require(Shared:WaitForChild("Parts"))
local Splash = require(Shared:WaitForChild("Splash"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))

local Shells = {}

type Shell = {
	body: PVInstance,
	from: Vector3,
	to: Vector3,
	firedAt: number,
	lands: number,
	-- Which way its tube points, if it came out of one.
	pipe: Vector3?,
}

-- The mark on the ground, and the ring in it that closes in. The shells of one salvo share one mark.
type Mark = {
	warning: Lob.Warning,
	landsAt: number,
	firedAt: number,
	part: BasePart,
	ring: Frame?,
}

-- Blue for the player's own side and red for everyone else.
local FRIENDLY, HOSTILE = Color3.fromRGB(70, 150, 255), Color3.fromRGB(255, 60, 50)
-- Around every line of a mark, so that it shows on sand.
local OUTLINE = Color3.fromRGB(35, 35, 38)
local SHELL_COLOR = Color3.fromRGB(255, 190, 90)
local SHELL_SIZE = Vector3.new(3, 3, 8)
-- How long the streak behind a plain shell lasts, in seconds.
local STREAK = 0.35
-- A shell for thin pipes is this much thinner.
local THIN = Vector3.new(0.8, 0.8, 1)
-- How far a mark floats over the ground, in studs. A hostile one lies on top where two marks meet.
local FRIENDLY_LIFT, HOSTILE_LIFT = 1, 1.5
-- From how far a shell and its mark show, in studs. The player's own always do, because guns reach further.
local FARTHEST = 1500
-- How much of the mark's plane the outer ring fills.
local RING_SHARE = 0.95
-- The burst of a plain mortar, for a gun that this device hasn't loaded.
local BURST = 50
-- The whistle of a mortar shell that comes down lasts this long, in seconds.
local WHISTLE = 1.9

local shells: { [Shell]: true } = {}
local marks: { [Mark]: true } = {}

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

local function circle(parent: Instance, color: Color3, thickness: number)
	local frame = Instance.new("Frame")
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.Position = UDim2.fromScale(0.5, 0.5)
	frame.Size = UDim2.fromScale(1, 1)
	frame.BackgroundTransparency = 1
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = frame
	local line = Instance.new("UIStroke")
	line.Color = color
	line.Thickness = thickness
	line.Parent = frame
	frame.Parent = parent
end

-- An invisible square in the middle of the mark.
local function square(parent: Instance, share: number): Frame
	local frame = Instance.new("Frame")
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.Position = UDim2.fromScale(0.5, 0.5)
	frame.Size = UDim2.fromScale(share, share)
	frame.BackgroundTransparency = 1
	frame.Parent = parent
	return frame
end

local function ring(parent: Instance, color: Color3, thickness: number): Frame
	local frame = square(parent, RING_SHARE)
	circle(frame, OUTLINE, thickness + 6)
	circle(frame, color, thickness)
	return frame
end

local function bar(parent: Instance, color: Color3, across: number, long: number, turn: number)
	local frame = Instance.new("Frame")
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.Position = UDim2.fromScale(0.5 + across, 0.12)
	frame.Size = UDim2.fromScale(0.02, long)
	frame.Rotation = turn
	frame.BackgroundColor3 = color
	frame.BorderSizePixel = 0
	local line = Instance.new("UIStroke")
	line.Color = OUTLINE
	line.Thickness = 3
	line.Parent = frame
	frame.Parent = parent
end

-- On all four sides, arrows that point in for a hostile shell and two ticks for a friendly one, so that nobody has to
-- tell the colors apart.
local function addSigns(gui: SurfaceGui, friendly: boolean, color: Color3)
	for side = 0, 3 do
		local frame = square(gui, RING_SHARE)
		frame.Rotation = side * 90
		if friendly then
			bar(frame, color, -0.025, 0.08, 0)
			bar(frame, color, 0.025, 0.08, 0)
		else
			bar(frame, color, -0.035, 0.1, -45)
			bar(frame, color, 0.035, 0.1, 45)
		end
	end
end

-- One ring shows how far the burst reaches, and the other closes in until the shell lands.
local function addMark(ground: RaycastResult, warning: Lob.Warning): (BasePart, Frame?)
	local color = if warning.friendly then FRIENDLY else HOSTILE
	local lift = if warning.friendly then FRIENDLY_LIFT else HOSTILE_LIFT
	local part = Instance.new("Part")
	plain(part)
	part.Name = "LandingMark"
	part.Transparency = 1
	local up = if math.abs(ground.Normal.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
	part.CFrame = CFrame.lookAlong(ground.Position + ground.Normal * lift, ground.Normal, up)
	-- A little bigger than the burst, so that the outer ring is exactly as wide as the burst.
	local width = 2 * warning.radius / RING_SHARE
	part.Size = Vector3.new(width, width, 0.1)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.CanvasSize = Vector2.new(400, 400)
	gui.LightInfluence = 0
	-- No limit. Whether it is close enough to show was decided before.
	gui.MaxDistance = 0
	gui.Parent = part
	ring(gui, color, 8)
	addSigns(gui, warning.friendly, color)
	local closing = if GuiService.ReducedMotionEnabled then nil else ring(gui, color, 5)
	part.Parent = workspace
	return part, closing
end

local function isMarked(warning: Lob.Warning): boolean
	for mark in marks do
		if Lob.join(mark, warning) then
			return true
		end
	end
	return false
end

-- The model of a shell is `GradeEffects.Parts.<part id>.Shell`, or else `GradeEffects.Shell`. Its front is its nose.
-- Until there is one, the shell is a plain glowing block with a streak and dark smoke behind it.
local function newBody(gun: BasePart?): PVInstance
	local folder = ReplicatedStorage:FindFirstChild("GradeEffects")
	local parts = folder and folder:FindFirstChild("Parts")
	local set = parts and gun and parts:FindFirstChild(gun.Name)
	local own = set and set:FindFirstChild("Shell")
	local model = own or (folder and folder:FindFirstChild("Shell"))
	local thin = if gun and not own and Barrel.isThin(gun.Name) then THIN else Vector3.one
	local copy = model and model:Clone()
	if copy and copy:IsA("PVInstance") then
		if copy:IsA("BasePart") then
			copy.Size *= thin
		end
		return copy
	end
	local body = Instance.new("Part")
	plain(body)
	body.Name = "Shell"
	body.Material = Enum.Material.Neon
	body.Color = SHELL_COLOR
	body.Size = SHELL_SIZE * thin
	local above, below = Instance.new("Attachment"), Instance.new("Attachment")
	above.Position = Vector3.new(0, body.Size.Y / 2, body.Size.Z / 2)
	below.Position = Vector3.new(0, -body.Size.Y / 2, body.Size.Z / 2)
	above.Parent, below.Parent = body, body
	local streak = Instance.new("Trail")
	streak.Attachment0, streak.Attachment1 = above, below
	streak.Color = ColorSequence.new(SHELL_COLOR)
	streak.Transparency = NumberSequence.new(0.2, 1)
	streak.WidthScale = NumberSequence.new(1, 0)
	streak.Lifetime = STREAK
	streak.FaceCamera = true
	streak.Parent = body
	if gun then
		Bursts.trail(body, gun, false)
	end
	return body
end

local function place(shell: Shell, share: number)
	local at, way = Lob.show(shell.from, shell.to, share, shell.pipe or Vector3.yAxis)
	-- It flies almost straight up and down, so its roll follows its side instead of the sky.
	local ahead = shell.to - shell.from
	local side = Vector3.new(-ahead.Z, 0, ahead.X)
	local up = if side.Magnitude > 1e-3 then side:Cross(way) else Vector3.zAxis
	shell.body:PivotTo(CFrame.lookAlong(at, way, up))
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
	if not camera then
		return
	end
	local farthest = if Bursts.isOwn(shot.gun) then math.huge else FARTHEST + MechSize.pulledBack(camera)
	if (shot.to - camera.CFrame.Position).Magnitude > farthest then
		return
	end
	-- The mark lies on the ground, also when a mech stands there now.
	local ground = Shells.under(shot.to, if mechs then { mechs } else {})
	local to = if ground then ground.Position else shot.to
	local now = os.clock()
	local part = shot.gun and Parts.list[shot.gun.Name]
	local warning: Lob.Warning = {
		friendly = isFriendly(shot.gun),
		radius = if part and part.gun then part.gun.splash or BURST else BURST,
		to = to,
		landsAt = now + lands,
	}
	if ground and not isMarked(warning) then
		local plane, closing = addMark(ground, warning)
		local mark: Mark = { warning = warning, landsAt = warning.landsAt, firedAt = now, part = plane, ring = closing }
		marks[mark] = true
	end
	-- Only for looks: the server measures from the front of the block.
	local gun = shot.gun
	local mouth = gun and Barrel.mouth(gun, shot.to)
	local shell: Shell = {
		body = newBody(gun),
		from = mouth or shot.from,
		to = to,
		firedAt = now,
		lands = lands,
		pipe = if gun and mouth then Barrel.pipe(gun, shot.to) else nil,
	}
	if gun and Parts.jobs[gun.Name] == "Mortar" then
		task.delay(math.max(0, lands - WHISTLE), function()
			GameSounds.play("MortarFall", to)
		end)
	end
	place(shell, 0)
	shell.body.Parent = workspace
	shells[shell] = true
	if gun then
		Bursts.flash(gun, shell.body:GetPivot())
	end
end

function Shells.start()
	RunService.PreRender:Connect(function()
		local now = os.clock()
		for shell in table.clone(shells) do
			local share = (now - shell.firedAt) / shell.lands
			if share >= 1 then
				shells[shell] = nil
				shell.body:Destroy()
				continue
			end
			place(shell, share)
		end
		for mark in table.clone(marks) do
			if now >= mark.landsAt then
				marks[mark] = nil
				mark.part:Destroy()
			elseif mark.ring then
				local width = RING_SHARE * (mark.landsAt - now) / (mark.landsAt - mark.firedAt)
				mark.ring.Size = UDim2.fromScale(width, width)
			end
		end
	end)
end

return Shells

--!strict
-- Keeps a big ball round at its edge. Roblox draws a ball part with flat faces, and once it is tens of studs wide they
-- show as corners along its outline. Seen from outside, a flat circle that faces the camera draws the ball in its place,
-- as wide as the ball looks from there. Seen from inside there is no outline, so the ball part itself shows there.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Round = {}

-- "Shell" is a see-through bubble with a bright edge, and "Dome" is one that comes out of the ground. "Solid" is filled
-- all over, like the dark copy of an effect.
export type Look = "Shell" | "Dome" | "Solid"

-- How clear the middle of a shell is. Its edge is a thin bright line inside a wider soft one, in pixels.
local SHELL_FILL, EDGE, SOFT_EDGE, SOFT_CLEAR = 0.85, 2, 6, 0.75
-- How much of the circle the soft edge fills, so it sits just inside the bright one.
local SOFT_FILLS = 0.96
-- How far the bright edge is toward white.
local EDGE_WHITE = 0.5
-- The dark line around the bright one, as text on the HUD has. Without it the edge disappears in front of a bright sky.
local DARK_EDGE, EDGE_BLACK = 2, 0.6
-- The fill of a dome and of a solid circle fades between these shares of its height, from its top. The circle stands
-- upright in the middle of its ball, so on the ground its color would end in a straight line.
local FADES_FROM, FADES_TO = 0.3, 0.55
-- Close to the ball the circle would grow without end. It never gets wider than this many times the ball.
local MOST_WIDE = 4

local function circle(parent: Instance, share: number): Frame
	local frame = Instance.new("Frame")
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.Position = UDim2.fromScale(0.5, 0.5)
	frame.Size = UDim2.fromScale(share, share)
	frame.BorderSizePixel = 0
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = frame
	frame.Parent = parent
	return frame
end

local function edge(frame: Frame, thickness: number): UIStroke
	local line = Instance.new("UIStroke")
	line.Thickness = thickness
	line.Parent = frame
	return line
end

-- Draws `ball` as a circle while the camera is outside it, until the ball is gone. The circle follows the ball's size,
-- place, color and transparency, so whatever moves or fades the ball moves and fades the circle too.
function Round.keep(ball: BasePart, look: Look)
	local gui = Instance.new("BillboardGui")
	gui.Name = "Round"
	gui.Adornee = ball
	gui.LightInfluence = 0
	gui.MaxDistance = math.huge
	gui.ResetOnSpawn = false
	local isShell = look ~= "Solid"
	local body = circle(gui, 1)
	local line = if isShell then edge(body, EDGE) else nil
	local dark = if isShell then circle(body, 1) else nil
	local darkLine = if dark then edge(dark, DARK_EDGE) else nil
	if dark then
		dark.BackgroundTransparency = 1
		dark.Size += UDim2.fromOffset(2 * EDGE, 2 * EDGE)
	end
	local soft = if isShell then circle(body, SOFT_FILLS) else nil
	local softLine = if soft then edge(soft, SOFT_EDGE) else nil
	if soft then
		soft.BackgroundTransparency = 1
	end
	if look ~= "Shell" then
		local fade = Instance.new("UIGradient")
		fade.Rotation = 90
		fade.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(FADES_FROM, 0),
			NumberSequenceKeypoint.new(FADES_TO, 1),
			NumberSequenceKeypoint.new(1, 1),
		})
		fade.Parent = body
	end
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	local connection: RBXScriptConnection
	connection = RunService.PreRender:Connect(function()
		local camera = workspace.CurrentCamera
		if not ball.Parent or not camera then
			connection:Disconnect()
			gui:Destroy()
			return
		end
		local radius = ball.Size.X / 2
		local distance = (camera.CFrame.Position - ball.Position).Magnitude
		local isOutside = distance > radius
		gui.Enabled = isOutside
		ball.LocalTransparencyModifier = if isOutside then 1 else 0
		if not isOutside then
			return
		end
		-- Up close a ball looks wider than a circle of its size at its middle.
		local wide = math.min(2 * radius * distance / math.sqrt(distance ^ 2 - radius ^ 2), MOST_WIDE * 2 * radius)
		gui.Size = UDim2.fromScale(wide, wide)
		local solid = 1 - ball.Transparency
		body.BackgroundColor3 = ball.Color
		body.BackgroundTransparency = 1 - solid * (if isShell then 1 - SHELL_FILL else 1)
		local bright = ball.Color:Lerp(Color3.new(1, 1, 1), EDGE_WHITE)
		if line and darkLine and softLine then
			darkLine.Color = ball.Color:Lerp(Color3.new(), EDGE_BLACK)
			darkLine.Transparency = 1 - solid
			line.Color = bright
			line.Transparency = 1 - solid
			softLine.Color = ball.Color
			softLine.Transparency = 1 - solid * (1 - SOFT_CLEAR)
		end
	end)
end

return Round

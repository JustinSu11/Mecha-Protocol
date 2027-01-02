--!strict
-- The first thing a player sees: our own screen in place of Roblox's while they join, with a picture, words of the show,
-- a tip and how far it is (docs/screens/ten). Roblox copies this folder to the player before anything else, so it may
-- only use the modules that lie next to it. default.project.json puts them there from src/shared and src/client.
--
-- A player who was moved here from another server keeps seeing the loading screen they left with: the copy that came
-- along goes up instead, and LoadingScreen takes it away.
local ContentProvider = game:GetService("ContentProvider")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local RunService = game:GetService("RunService")
local TeleportService = game:GetService("TeleportService")
local FxImages = require(script.Parent:WaitForChild("FxImages"))
local GameConfig = require(script.Parent:WaitForChild("GameConfig"))
local Loading = require(script.Parent:WaitForChild("Loading"))
local LoadingWords = require(script.Parent:WaitForChild("LoadingWords"))
local ScreenColors = require(script.Parent:WaitForChild("ScreenColors"))
local TextPx = require(script.Parent:WaitForChild("TextPx"))
local TvFit = require(script.Parent:WaitForChild("TvFit"))
local UiImages = require(script.Parent:WaitForChild("UiImages"))

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")

local carried = TeleportService:GetArrivingTeleportGui()
if carried and carried.Name == Loading.SCREEN then
	carried.Parent = playerGui
	ReplicatedFirst:RemoveDefaultLoadingScreen()
	-- Also when the rest of the game never starts, nobody stays behind it.
	local since = carried:GetAttribute("Since")
	local took = if type(since) == "number" then os.time() - since else 0
	task.delay(math.clamp(Loading.MOVE_MOST - took, 0, Loading.MOVE_MOST), function()
		carried:Destroy()
	end)
	return
end

-- The mark on the red mech of the first fight is what tells a new player their goal. With the rest of the pictures its
-- arrows came seconds after this screen had gone, so they load before everything else.
local isMarkThere = false
task.spawn(function()
	local marks = {}
	for name, id in FxImages do
		if string.match(name, "^Mark") then
			local mark = Instance.new("Decal")
			mark.Texture = id
			table.insert(marks, mark)
		end
	end
	ContentProvider:PreloadAsync(marks)
	isMarkThere = true
end)

local BONE, INK = Color3.fromHex(ScreenColors.list.bone), Color3.fromHex(ScreenColors.list.ink)
local HEAD, DIM = Color3.fromHex(ScreenColors.list.head), Color3.fromHex(ScreenColors.list.dim)
local TITLE = Font.new(Font.fromEnum(Enum.Font.Oswald).Family, Enum.FontWeight.SemiBold)
local BODY = Font.new(Font.fromEnum(Enum.Font.TitilliumWeb).Family, Enum.FontWeight.SemiBold)
-- Over every other screen of ours, LoadingScreen and what it carries included.
local ORDER = 110
-- How long the picture takes to come up once it is there, in seconds.
local COMES_UP = 0.3
-- How see-through it is until then. Roblox never loads a picture that is fully see-through, as seen in Studio on 2026-12-25.
local HIDDEN = 0.99

local function layer(name: string, order: number, insets: Enum.ScreenInsets): ScreenGui
	local gui = Instance.new("ScreenGui")
	gui.Name = name
	gui.DisplayOrder = order
	gui.ScreenInsets = insets
	gui.ResetOnSpawn = false
	return gui
end

local function frame(parent: Instance, color: Color3?): Frame
	local made = Instance.new("Frame")
	made.BorderSizePixel = 0
	made.BackgroundColor3 = color or INK
	made.BackgroundTransparency = if color then 0 else 1
	made.Parent = parent
	return made
end

-- The picture reaches the real edges of the glass. The words keep clear of a notch.
local glass = layer("JoinGlass", ORDER, Enum.ScreenInsets.None)
local content = layer("JoinScreen", ORDER + 1, Enum.ScreenInsets.DeviceSafeInsets)
local back = frame(glass, Color3.fromHex(ScreenColors.list.base))
back.Size = UDim2.fromScale(1, 1)
-- Nothing under it can be pressed.
back.Active = true
local picture = Instance.new("ImageLabel")
picture.BackgroundTransparency = 1
picture.Size = UDim2.fromScale(1, 1)
picture.ScaleType = Enum.ScaleType.Crop
picture.ImageTransparency = HIDDEN
picture.Image = UiImages.icon("LoadingJoin") or ""
picture.Parent = back
-- Darker at the bottom, behind the words.
local veil = frame(back, INK)
veil.Size = UDim2.fromScale(1, 1)
local shade = Instance.new("UIGradient")
shade.Rotation = 90
shade.Transparency = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1),
	NumberSequenceKeypoint.new(0.48, 1),
	NumberSequenceKeypoint.new(1, 0.06),
})
shade.Parent = veil
glass.Parent = playerGui
content.Parent = playerGui
ReplicatedFirst:RemoveDefaultLoadingScreen()
-- It covers everything, so it also goes when something below breaks.
task.delay(Loading.MOVE_MOST + Loading.FADE, function()
	content:Destroy()
	glass:Destroy()
end)

-- Until Roblox knows how big the screen is, it says one pixel. The words wait for that, and not for ever.
local startedAt = os.clock()
while (not workspace.CurrentCamera or workspace.CurrentCamera.ViewportSize.X <= 1) and os.clock() - startedAt < 2 do
	RunService.PreRender:Wait()
end
local camera = workspace.CurrentCamera
local screen = if camera and camera.ViewportSize.X > 1 then camera.ViewportSize else Vector2.new(1280, 720)
local scale = TvFit.scale(GuiService.ViewportDisplaySize == Enum.DisplaySize.Large, screen.X, screen.Y)
local isPhone = TextPx.isPhone(screen.X / scale, screen.Y / scale)
-- The numbers of LoadingScreen, so that both look like one screen. They are multiplied here instead of by a UIScale,
-- because Roblox measures wrapped text wrong under one.
local function pick(pc: number, phone: number): number
	return math.round((if isPhone then phone else pc) * scale)
end
local function letters(pc: number, phone: number): number
	return math.round(TextPx.size(if isPhone then phone else pc, isPhone) * scale)
end

local side, gap = pick(40, 20), pick(20, 9)
local room = screen.X - 2 * side
-- How far up from the bottom the next thing goes. They stand on each other, from the steps up to the name.
local up = pick(30, 14)

-- A label over the last one, with room for `lines` lines.
local function label(parent: Instance, size: number, font: Font, color: Color3, lines: number): TextLabel
	local made = Instance.new("TextLabel")
	made.BackgroundTransparency = 1
	made.AnchorPoint = Vector2.new(0, 1)
	made.Position = UDim2.new(0, side, 1, -up)
	made.Size = UDim2.new(1, -2 * side, 0, size * lines + 4)
	made.TextWrapped = lines > 1
	made.TextXAlignment = Enum.TextXAlignment.Left
	made.TextYAlignment = Enum.TextYAlignment.Top
	made.FontFace = font
	made.TextSize = size
	made.TextColor3 = color
	-- The shadow of the other screens, so the letters stand out on any picture.
	for _, look in { { drop = 1, blur = 3 }, { drop = 0, blur = 2 } } do
		local shadow = Instance.new("UIShadow")
		shadow.Mode = Enum.ApplyShadowMode.Text
		shadow.Color = Color3.new()
		shadow.Transparency = 0
		shadow.Offset = UDim2.fromOffset(0, look.drop)
		shadow.BlurRadius = UDim.new(0, look.blur)
		shadow.Parent = made
	end
	made.Parent = parent
	up += size * lines + 4 + gap
	return made
end
-- How many lines `count` letters of a text need. One is a little under half as wide as its line is tall.
local function linesOf(count: number, size: number): number
	return math.max(math.ceil(count * size * 0.36 / room), 1)
end

local stepText, barTall, barGap = letters(14, 11), pick(5, 4), pick(8, 5)
local steps: { { bar: Frame, words: TextLabel } } = {}
for at, words in Loading.JOIN do
	local column = frame(content)
	column.AnchorPoint = Vector2.new(0, 1)
	column.Position = UDim2.new((at - 1) / 3, side + math.round((1 - at) * (2 * side - barGap) / 3), 1, -up)
	column.Size = UDim2.new(1 / 3, -math.round((2 * side + 2 * barGap) / 3), 0, barTall + stepText + pick(6, 3))
	local bar = frame(column, BONE)
	bar.Size = UDim2.new(1, 0, 0, barTall)
	local under = Instance.new("TextLabel")
	under.BackgroundTransparency = 1
	under.AnchorPoint = Vector2.new(0, 1)
	under.Position = UDim2.fromScale(0, 1)
	under.Size = UDim2.new(1, 0, 0, stepText)
	under.TextXAlignment = Enum.TextXAlignment.Left
	under.FontFace = BODY
	under.TextSize = stepText
	under.Text = words
	under.Parent = column
	steps[at] = { bar = bar, words = under }
end
up += barTall + stepText + pick(6, 3) + gap
local tipSize, lineSize = letters(18, 13), letters(24, 15)
local tip = label(content, tipSize, BODY, BONE, linesOf(LoadingWords.LONGEST + 6, tipSize))
tip.RichText = true
local line = label(content, lineSize, BODY, HEAD, linesOf(LoadingWords.LONGEST_LINE, lineSize))
up -= gap - pick(8, 4)
local title = string.upper(GameConfig.GameName)
-- An upright phone is too narrow for the full size.
local widest = math.floor(room / TextPx.capitals(title, 100) * 100 * TextPx.LINE)
label(content, math.min(letters(84, 46), widest), TITLE, HEAD, 1).Text = title

local seen: { [string]: boolean } = {}
line.Text = LoadingWords.pick(LoadingWords.JOIN, seen, math.random())
local tipText, tipAt = "", 0
local function nextTip(now: number)
	-- Nobody knows yet how far this player is.
	tipText, tipAt = LoadingWords.pick(LoadingWords.tips("Hangar"), seen, math.random(), tipText), now
	tip.Text = `<font face="Oswald" weight="600" size="{letters(16, 12)}">TIP</font>   {tipText}`
end

local loadedAt: number? = nil
local pictureAt: number? = nil
nextTip(startedAt)
while true do
	local now = os.clock()
	if not loadedAt and game:IsLoaded() then
		loadedAt = now
	end
	local loadedFor = if loadedAt then now - loadedAt else nil
	local isFirstFight = player:GetAttribute("InFirstFight") == true
	local character = player.Character
	local isReady = player:GetAttribute("XP") ~= nil
		and character ~= nil
		and character:FindFirstChild("HumanoidRootPart") ~= nil
		and not Loading.waitsForMark(isFirstFight, isMarkThere, loadedFor)
	local step = Loading.joining(loadedFor, isReady, now - startedAt)
	-- Someone who goes straight into a match gets the screen with their arena on it.
	local other = playerGui:FindFirstChild("LoadingScreen")
	if not step or (other and other:IsA("ScreenGui") and other.Enabled) then
		break
	end
	for at, each in steps do
		each.bar.BackgroundTransparency = Loading.bar(at, step)
		each.words.TextColor3 = if at > step then DIM else BONE
	end
	if now - tipAt >= LoadingWords.EVERY then
		nextTip(now)
	end
	if picture.IsLoaded then
		local since = pictureAt or now
		pictureAt = since
		picture.ImageTransparency = HIDDEN * (1 - math.min((now - since) / COMES_UP, 1))
	end
	RunService.PreRender:Wait()
end

-- The words go at once and the picture fades, as on the other loading screen.
content:Destroy()
local goneAt, wasPicture = os.clock(), picture.ImageTransparency
while os.clock() - goneAt < Loading.FADE do
	local gone = (os.clock() - goneAt) / Loading.FADE
	back.BackgroundTransparency, veil.BackgroundTransparency = gone, gone
	picture.ImageTransparency = wasPicture + (1 - wasPicture) * gone
	RunService.PreRender:Wait()
end
glass:Destroy()

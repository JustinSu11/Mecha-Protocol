--!strict
-- Shows where the player's guns aim: four pale ticks around a dot when at least one can reach it, and a red cross
-- when none can, also once every gun has broken off.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Airborne = require(Shared:WaitForChild("Airborne"))
local Barrel = require(Shared:WaitForChild("Barrel"))
local Bloom = require(Shared:WaitForChild("Bloom"))
local Energy = require(Shared:WaitForChild("Energy"))
local FightFeel = require(Shared:WaitForChild("FightFeel"))
local Parts = require(Shared:WaitForChild("Parts"))
local PunchReach = require(Shared:WaitForChild("PunchReach"))
local WeaponPick = require(Shared:WaitForChild("WeaponPick"))
local ScreenFit = require(Shared:WaitForChild("ScreenFit"))
local Carried = require(script.Parent:WaitForChild("Carried"))
local TouchButtons = require(script.Parent:WaitForChild("TouchButtons"))
local Trigger = require(script.Parent:WaitForChild("Trigger"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local WorkingParts = require(script.Parent:WaitForChild("WorkingParts"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local Crosshair = {}

-- In pixels: how big the whole mark is, how long and thick its ticks are, and the gap they leave around the dot.
local SIZE, TICK, THICK, GAP = 38, 9, 2, 7
-- Seconds the ticks take to slide out when a railgun leaves the ground, and back when it lands.
local EASE = 0.15
-- How often it looks whether the mech is off the ground, in seconds.
local CHECK_EVERY = 0.1

-- A small bar with a dark edge, so it shows against both sky and scrap.
local function bar(parent: Instance, width: number, height: number, color: Color3): Frame
	local made = Instance.new("Frame")
	made.AnchorPoint = Vector2.new(0.5, 0.5)
	made.Position = UDim2.fromScale(0.5, 0.5)
	made.Size = UDim2.fromOffset(width, height)
	made.BackgroundColor3 = color
	made.BorderSizePixel = 0
	Ui.stroke(made, Ui.colors.ink)
	made.Parent = parent
	return made
end

local function group(parent: Instance): Frame
	local made = Instance.new("Frame")
	made.Size = UDim2.fromScale(1, 1)
	made.BackgroundTransparency = 1
	made.Parent = parent
	return made
end

-- Weapon energy shows as two arcs around the mark, where the eye already is, as in Robocraft. Teal, because blue is the
-- shield and violet the abilities. They blink red while no gun left can pay for a shot.
local ENERGY_COLOR = Color3.fromHex("#2ee6c4")
local BLINK = 0.25
-- How thick an arc is in pixels, and the shares of the ring's radius it is cut to: where it starts, seen from the
-- middle, and half its height.
local ARC, ARC_FROM, ARC_HALF = 6, 0.65, 0.72
-- In a new player's first fight they only show with less than this share left. They would lie on the circle around the
-- red mech, and holding FIRE there never gets below it.
local FIRST_FIGHT_FROM = 0.5

type Meter = { set: (radius: number, share: number, color: Color3) -> () }

local function window(parent: Instance): Frame
	local made = Instance.new("Frame")
	made.BackgroundTransparency = 1
	made.ClipsDescendants = true
	made.Parent = parent
	return made
end

local function ring(parent: Instance, color: Color3): (Frame, UIStroke)
	local made = Instance.new("Frame")
	made.AnchorPoint = Vector2.new(0.5, 0.5)
	made.BackgroundTransparency = 1
	Ui.corner(made, 999)
	made.Parent = parent
	return made, Ui.stroke(made, color, ARC)
end

-- An arc is a whole ring in a window that only shows its left or right side. A second window over it, as tall as the
-- energy that is left, shows the bright ring. `side` is -1 for the left arc and 1 for the right one.
local function meter(parent: Instance, side: number): Meter
	local frame = window(parent)
	frame.AnchorPoint = Vector2.new(if side < 0 then 1 else 0, 0.5)
	local dim, dimStroke = ring(frame, Ui.colors.ink)
	dimStroke.Transparency = 0.5
	local fill = window(frame)
	fill.AnchorPoint = Vector2.new(0, 1)
	fill.Position = UDim2.fromScale(0, 1)
	local bright, stroke = ring(fill, ENERGY_COLOR)
	return {
		set = function(radius: number, share: number, color: Color3)
			local from, half = radius * ARC_FROM, radius * ARC_HALF
			local width = radius + ARC - from
			frame.Position = UDim2.new(0.5, side * from, 0.5, 0)
			frame.Size = UDim2.fromOffset(width, 2 * half)
			fill.Size = UDim2.fromScale(1, share)
			-- Where the middle of the ring is, counted from the window's left edge.
			local middle = if side < 0 then width + from else -from
			dim.Position = UDim2.new(0, middle, 0.5, 0)
			bright.Position = UDim2.new(0, middle, 1, -half)
			dim.Size = UDim2.fromOffset(2 * radius, 2 * radius)
			bright.Size = dim.Size
			stroke.Color = color
		end,
	}
end

-- The kind of weapon that fires now. Only that kind counts for the mark and the energy.
local function firingKind(mech: Model): string?
	return WeaponPick.firing(Carried.of(mech).carried, mech:GetAttribute("Weapon"))
end

-- What the cheapest shot of the mech's firing guns costs, or nothing when it has no gun left.
local function cheapest(mech: Model): number?
	local least: number? = nil
	local kind = firingKind(mech)
	for _, block in WorkingParts.of(mech) do
		local part = Parts.list[block.Name]
		if part and part.gun and block:IsA("BasePart") and Parts.jobs[block.Name] == kind then
			local cost = Energy.cost(part.gun)
			least = if least then math.min(least, cost) else cost
		end
	end
	return least
end

-- Whether the mech has a gun that fires now and too little weapon energy left for even one shot.
local function isShort(mech: Model, now: number): boolean
	local least = cheapest(mech)
	return least ~= nil and Energy.of(mech, now) < least
end

-- Whether the mech has a gun or fist of the picked kind left, and whether any of them can reach the target.
local function check(mech: Model, target: Vector3): (boolean, boolean)
	local armed = false
	local kind = firingKind(mech)
	for _, block in WorkingParts.of(mech) do
		local part = Parts.list[block.Name]
		local gun = part and part.gun
		if gun and block:IsA("BasePart") and Parts.jobs[block.Name] == kind then
			armed = true
			-- An arm reaches as soon as the fire button would throw a punch.
			local reached = if gun.punch
				then PunchReach.find(mech, block, target)
				else Barrel.muzzle(mech, block, target)
			if reached then
				return true, true
			end
		end
	end
	return armed, false
end

function Crosshair.start()
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "Crosshair"
	-- Behind the match results, which can show while someone aims in a practice arena.
	gui.DisplayOrder = -1
	gui.ResetOnSpawn = false
	-- The aim spot counts from the very top of the screen.
	gui.IgnoreGuiInset = true
	local mark = Instance.new("Frame")
	mark.AnchorPoint = Vector2.new(0.5, 0.5)
	mark.Size = UDim2.fromOffset(SIZE, SIZE)
	mark.BackgroundTransparency = 1
	mark.Visible = false
	mark:AddTag(Ui.CONTROL)
	mark.Parent = gui
	local ticks, cross = group(mark), group(mark)
	bar(ticks, THICK, THICK, Ui.colors.bone)
	-- Each tick with the way it points out from the dot.
	local arms: { { frame: Frame, x: number, y: number } } = {
		{ frame = bar(ticks, THICK, TICK, Ui.colors.bone), x = 0, y = -1 },
		{ frame = bar(ticks, THICK, TICK, Ui.colors.bone), x = 0, y = 1 },
		{ frame = bar(ticks, TICK, THICK, Ui.colors.bone), x = -1, y = 0 },
		{ frame = bar(ticks, TICK, THICK, Ui.colors.bone), x = 1, y = 0 },
	}
	bar(cross, THICK + 1, SIZE - 8, Ui.colors.bad).Rotation = 45
	bar(cross, THICK + 1, SIZE - 8, Ui.colors.bad).Rotation = -45
	-- The energy, which means nothing without a gun.
	local readout = group(mark)
	local meters = { meter(readout, -1), meter(readout, 1) }
	local percent = Ui.label(readout, "", 13, Ui.fonts.number)
	-- The signs over the arena's places find it by this name to keep clear of it.
	percent.Name = "Energy"
	percent.AnchorPoint = Vector2.new(0, 0.5)
	percent.Size = UDim2.fromOffset(44, 16)
	percent.TextXAlignment = Enum.TextXAlignment.Left
	Ui.outline(percent)
	gui.Parent = player:WaitForChild("PlayerGui")

	-- How far off the aim the ticks show a railgun shot to land, in degrees.
	local strays = 0
	-- Whether the mech was off the ground when that was last checked, which goes through all of its blocks.
	local airborne, sinceCheck = false, 0

	RunService.PreRender:Connect(function(elapsed: number)
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		local spot = Trigger.aimSpot()
		mark.Visible = false
		if not spot or not mech or not mech:IsA("Model") or mech:GetAttribute("Armed") ~= true then
			return
		end
		local target = Trigger.aimPoint(mech)
		if not target then
			return
		end
		local armed, reaches = check(mech, target)
		-- With every gun shot off, the cross stays, so the pilot still sees where they look.
		local guns = Carried.of(mech)
		local isDisarmed = #guns.carried == 0 and WeaponPick.hasGun(guns.all)
		mark.Visible = armed or isDisarmed
		local at = TvScale.at(spot)
		mark.Position = UDim2.fromOffset(at.X, at.Y)
		ticks.Visible = reaches
		cross.Visible = not reaches
		-- Smaller on a phone held sideways, as in the design.
		local small = TvScale.size(gui).Y < 500
		local radius = if small then 32 else 43
		local now = workspace:GetServerTimeNow()
		-- Machine guns spread while held, and railguns are inaccurate in the air: the ticks slide out to the edge of
		-- where the shots can land, as in the game screens design. The energy arcs make room when the ticks would reach
		-- them.
		local spread = 0
		local camera = workspace.CurrentCamera
		local kind = firingKind(mech)
		sinceCheck += elapsed
		if kind == Airborne.JOB and sinceCheck > CHECK_EVERY then
			airborne, sinceCheck = Airborne.is(mech), 0
		end
		local most = if kind == Airborne.JOB and airborne then Airborne.DEGREES else 0
		local step = Airborne.DEGREES * elapsed / EASE
		strays += math.clamp(most - strays, -step, step)
		if camera then
			local degrees = if kind == Bloom.JOB then Bloom.of(mech, now) else strays
			spread = math.tan(math.rad(degrees)) / math.tan(math.rad(camera.FieldOfView / 2)) * TvScale.size(gui).Y / 2
		end
		local reach = GAP + spread + TICK / 2
		for _, arm in arms do
			arm.frame.Position = UDim2.new(0.5, arm.x * reach, 0.5, arm.y * reach)
		end
		radius = math.max(radius, GAP + spread + TICK + 6)
		local energy = Energy.of(mech, now)
		local isNews = player:GetAttribute("InFirstFight") ~= true or energy < Energy.FULL * FIRST_FIGHT_FROM
		readout.Visible = isNews and not isDisarmed
		local color = if isShort(mech, now) and os.clock() % (BLINK * 2) < BLINK then Ui.colors.bad else ENERGY_COLOR
		for _, made in meters do
			made.set(radius, energy / Energy.FULL, color)
		end
		-- The percent stays on the screen, even with the mouse at its edge or past it. It is 16 high and centered, so its
		-- top is 8 above where it is placed.
		local screen = TvScale.size(gui)
		local beside = radius + ARC + 6
		local y = ScreenFit.offset(at.Y - 8, radius * ARC_HALF - 8, 16, screen.Y, 4)
		local buttons = TouchButtons.boxes(gui.AbsolutePosition)
		local isRight = FightFeel.side(at.X, beside, 44, at.Y + y - 8, at.Y + y + 8, buttons) > 0
		percent.TextXAlignment = if isRight then Enum.TextXAlignment.Left else Enum.TextXAlignment.Right
		local x = ScreenFit.offset(at.X, if isRight then beside else -beside - 44, 44, screen.X, 4)
		percent.Position = UDim2.new(0.5, x, 0.5, y)
		percent.Text = `{math.floor(energy / Energy.FULL * 100)}%`
		percent.TextColor3 = color
	end)
end

return Crosshair

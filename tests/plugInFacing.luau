-- After plugging in, the mech keeps facing the way out, which is where the camera looks, until its pilot aims. In a
-- playtest it turned 56 degrees away before anyone steered: it already followed the pilot's aim, which was still wherever
-- they had left it on foot. Here the real client code pilots a mech, with stand-ins for the game around it.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local TextPx = require("../src/shared/TextPx")

local Enum, CFrame, Vector3 = roblox.Enum, roblox.CFrame, roblox.Vector3
local AHEAD, BESIDE, BACK = Vector3.new(0, 0, -1), Vector3.new(1, 0, 0), Vector3.new(0, 0, 1)
local Mouse, Touch = "KeyboardAndMouse", "Touch"

local function signal()
	local listeners: { any } = {}
	return {
		Connect = function(_, listener)
			table.insert(listeners, listener)
			return { Disconnect = function() end }
		end,
		fire = function(...)
			for _, listener in listeners do
				listener(...)
			end
		end,
	}
end

-- Something that answers every question with nothing, for the screens and sounds that don't matter here.
local function item(fields: { [string]: any }): any
	local self: any = {}
	function self:GetAttribute(name)
		return (fields.attributes or {})[name]
	end
	function self:SetAttribute() end
	function self:GetAttributeChangedSignal()
		return signal()
	end
	self.GetPropertyChangedSignal = self.GetAttributeChangedSignal
	function self:GetChildren()
		return fields.children or {}
	end
	function self:FindFirstChild()
		return nil
	end
	self.FindFirstChildOfClass = self.FindFirstChild
	function self:IsA(class)
		return class == fields.class
	end
	function self:IsDescendantOf()
		return true
	end
	self.ChildAdded, self.ChildRemoved, self.AncestryChanged = signal(), signal(), signal()
	self.Activated, self.OnClientEvent = signal(), signal()
	self.Destroying = { Once = function() end }
	for name, value in fields do
		self[name] = value
	end
	return self
end

-- Pilots a new mech that faces AHEAD, while the camera still looks to its right and a little down.
local function plugIn(device: string)
	local isHeld = device == Mouse
	local camera = { CFrame = CFrame.lookAlong(Vector3.zero, Vector3.new(1, -0.5, 0)) }
	local root = item({ class = "BasePart", Anchored = false, Position = Vector3.zero, CFrame = CFrame.new() })
	local mech = item({ class = "Model", Name = "7", attributes = { Piloted = true } })
	function mech:WaitForChild()
		return root
	end
	local steps, changed, began, frames = signal(), signal(), signal(), signal()
	local isWindowOpen = false
	local screens: { any } = {}
	local faced: any = nil
	local looked = 0
	local shows: { [string]: boolean } = {}
	local nothing = function() end
	local modules: { [string]: any } = {
		Ability = { of = nothing, LABELS = {} },
		Flight = require("../src/shared/Flight"),
		KeyNames = { follow = function() end },
		EdgeColumn = require("../src/shared/EdgeColumn"),
		Parts = { list = {} },
		ShopUi = {
			text = function(design: number)
				return TextPx.size(design, device == Touch)
			end,
		},
		HangarMenu = {
			tall = function()
				return 44
			end,
			edgeButton = function()
				return item({})
			end,
			sizeEdge = nothing,
			isOpen = function()
				return isWindowOpen
			end,
		},
		TouchButtons = {
			bind = nothing,
			unbind = nothing,
			show = function(name, isShown)
				shows[name] = isShown
			end,
		},
		Trigger = { arm = nothing },
		TvScale = {
			fit = nothing,
			size = function(shown)
				return shown.AbsoluteSize
			end,
		},
		MouseLock = {
			isHeld = function()
				return isHeld
			end,
		},
		MechCamera = {
			follow = nothing,
			release = nothing,
			lookAhead = function()
				looked += 1
			end,
		},
		MechDrive = {
			step = function(_, _, _, facing)
				faced = facing
			end,
			burning = function()
				return Vector3.zero
			end,
			tipWait = nothing,
			isFlying = function()
				return false
			end,
			crouchDepth = function()
				return 0
			end,
		},
	}
	local folder: any = {}
	function folder:WaitForChild(name)
		return modules[name] or self
	end
	function folder:FindFirstChild()
		return nil
	end
	local replicated = setmetatable({
		WaitForChild = function(_, name)
			return if name == "Tips" then item({ class = "RemoteEvent" }) else folder
		end,
	}, { __index = folder })
	local input = { PreferredInput = device, TouchEnabled = false, InputChanged = changed, InputBegan = began }
	local services: { [string]: any } = {
		ContextActionService = {
			BindAction = nothing,
			UnbindAction = nothing,
			GetAllBoundActionInfo = function()
				return {}
			end,
		},
		Players = {
			LocalPlayer = item({
				UserId = 7,
				WaitForChild = function()
					return item({})
				end,
			}),
		},
		ReplicatedStorage = replicated,
		RunService = { PreSimulation = steps, Heartbeat = frames },
		UserInputService = input,
	}
	local mechs = item({ children = { mech } })
	local source = fs.readFile("src/client/Pilot.luau")
	local Pilot = luau.load(luau.compile(source), {
		debugName = "Pilot",
		environment = {
			-- PreferredInput isn't in Lune.
			Enum = setmetatable({ PreferredInput = { Touch = Touch, KeyboardAndMouse = Mouse } }, {
				__index = function(_, name)
					return Enum[name]
				end,
			}),
			Vector3 = Vector3,
			UDim2 = roblox.UDim2,
			Instance = {
				new = function()
					local made = item({ AbsoluteSize = { X = 1000, Y = 600 } })
					table.insert(screens, made)
					return made
				end,
			},
			game = {
				GetService = function(_, name)
					return assert(services[name], name)
				end,
			},
			require = function(module)
				return module
			end,
			script = { Parent = folder },
			task = {
				spawn = function(run, ...)
					run(...)
				end,
			},
			typeof = roblox.typeof or typeof,
			workspace = {
				CurrentCamera = camera,
				WaitForChild = function()
					return mechs
				end,
			},
		},
	})()
	Pilot.start()
	return {
		root = root,
		-- Whether a button of the pilot shows after the next step, while the mech may fight or not.
		shows = function(name: string, isArmed: boolean): boolean
			mech.attributes.Armed = isArmed
			steps.fire(1 / 60)
			return shows[name] ~= false
		end,
		-- Which way the mech is told to face after the next step.
		facing = function()
			steps.fire(1 / 60)
			return faced
		end,
		look = function(way: any)
			camera.CFrame = CFrame.lookAlong(Vector3.zero, way)
		end,
		hold = function(on: boolean)
			isHeld = on
		end,
		move = function()
			changed.fire({ UserInputType = Enum.UserInputType.MouseMovement }, false)
		end,
		-- Whether the button to leave the mech shows, with a window such as the shop open or not.
		canLeave = function(isOpen: boolean): boolean
			isWindowOpen = isOpen
			frames.fire(1 / 60)
			for _, made in screens do
				if made.Name == "LeaveMech" then
					return made.Enabled
				end
			end
			error("There is no button to leave the mech")
		end,
		click = function(onMenu: boolean)
			began.fire({ UserInputType = Enum.UserInputType.MouseButton1 }, onMenu)
		end,
	}
end

local function same(a: any, b: any): boolean
	return a ~= nil and (a - b).Magnitude < 1e-3
end

local still = plugIn(Mouse)
for _ = 1, 120 do
	assert(same(still.facing(), AHEAD), "the mech turns away from the camera before its pilot aims")
end
still.click(true)
assert(same(still.facing(), AHEAD), "a click on a button turns the mech")
still.hold(false)
still.move()
assert(same(still.facing(), AHEAD), "a free cursor turns the mech")
still.hold(true)
still.move()
assert(same(still.facing(), BESIDE), "the mech doesn't follow the view once the mouse turns it")
-- It faces wherever the pilot looks, also with the crosshair on the ground close to the mech.
still.look(Vector3.new(0, -3, 1))
assert(same(still.facing(), BACK), "the mech doesn't face the crosshair when that is close to it")

local shooting = plugIn(Mouse)
shooting.facing()
shooting.click(false)
assert(same(shooting.facing(), BESIDE), "a shot without moving the mouse first doesn't turn the mech to its aim")

-- The lift turns the mech at its spawn point, and the camera with it.
local lifted = plugIn(Mouse)
lifted.facing()
lifted.root.Anchored = true
lifted.root.CFrame = CFrame.Angles(0, math.pi, 0)
assert(same(lifted.facing(), BACK), "the mech turns back to where it faced before the lift")

-- A phone aims with the middle of the screen, so the mech follows the view from the start.
assert(same(plugIn(Touch).facing(), BESIDE), "a mech on a phone doesn't follow the view")

-- In the hangar no mech may shoot, use its ability or spot, so on a phone these buttons come with the fight (Studio, 2026-12-26:
-- they showed on the lift and did nothing).
local parked = plugIn(Touch)
for _, name in { "Fire", "Ability", "Spot" } do
	assert(not parked.shows(name, false), `The {name} button shows on a mech that may not fight`)
	assert(parked.shows(name, true), `The {name} button doesn't come once the mech may fight`)
	assert(not parked.shows(name, false), `The {name} button stays after the fight`)
end

-- The shop is see-through, so the button to leave the mech hides behind it.
local shopping = plugIn(Touch)
assert(shopping.canLeave(false), "The button to leave the mech doesn't show")
assert(not shopping.canLeave(true), "The button to leave the mech shows through the shop")
assert(shopping.canLeave(false), "The button to leave the mech doesn't come back after the shop closes")

print(
	"ok: after plugging in, the mech faces the way out until its pilot aims, and the leave button hides behind the shop"
)

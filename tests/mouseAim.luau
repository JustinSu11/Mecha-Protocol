--!strict
-- Justin asked on 2026-12-22 for Robocraft's aim on a PC: the mouse turns the view and the crosshair stays in the
-- middle. Windows, the shop and the builder still need a free cursor, and touch and gamepads work as before.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local MouseAim = require("../src/shared/MouseAim")

-- Right and down with the mouse is right and down on the screen, and the view never flips over.
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local function lookAfter(x: number, y: number): any
	local pitch, yaw = MouseAim.turn(0, 0, x, y)
	return (CFrame.fromOrientation(pitch, yaw, 0) :: any).LookVector
end
assert(lookAfter(0, 0).Z < -0.999, "a still mouse turns the view")
assert(lookAfter(20, 0).X > 0.1, "moving the mouse right doesn't look right")
assert(lookAfter(-20, 0).X < -0.1, "moving the mouse left doesn't look left")
assert(lookAfter(0, 20).Y < -0.1, "moving the mouse down doesn't look down")
assert(lookAfter(0, -20).Y > 0.1, "moving the mouse up doesn't look up")
for _, far in { 5000, -5000 } do
	assert((lookAfter(0, far) - Vector3.zero).Z < -0.01, "the view flips over")
end

-- The real client code, with stand-ins for the game around it.
local open: { [string]: boolean } = {}
local function window(name: string): any
	return {
		isOpen = function()
			return open[name] == true
		end,
		showsResults = function()
			return open.results == true
		end,
	}
end
local step: () -> () = function() end
local alt, typing, piloted = false, false, true
local mech: any = {
	GetAttribute = function()
		return piloted
	end,
}
local present = true
local mechs = {
	FindFirstChild = function()
		return if present then mech else nil
	end,
}
local Enums: any = {
	RenderPriority = { Camera = { Value = 200 } },
	PreferredInput = { KeyboardAndMouse = "Mouse", Touch = "Touch", Gamepad = "Gamepad" },
	KeyCode = { LeftAlt = "LeftAlt" },
	MouseBehavior = { LockCenter = "LockCenter", Default = "Default" },
	CameraType = { Scriptable = "Scriptable", Custom = "Custom" },
}
local input: any = { PreferredInput = "Mouse", MouseBehavior = "Default", MouseIconEnabled = true }
function input:IsKeyDown(key)
	return key == "LeftAlt" and alt
end
function input:GetFocusedTextBox()
	return if typing then {} else nil
end
local chat = { IsFocused = false }
local gui, prompts, camera = { MenuIsOpen = false }, { Enabled = true }, { CameraType = "Custom" }
local modules: { [string]: any } = { MouseAim = MouseAim }
for _, name in { "AdminScreen", "HangarMenu", "InviteButton", "RevealScreen", "Tablet", "Wheel" } do
	modules[name] = window(name)
end
local folder: any = {}
function folder:WaitForChild(name)
	return modules[name] or self
end
local services: { [string]: any } = {
	GuiService = gui,
	Players = { LocalPlayer = { UserId = 7 } },
	ProximityPromptService = prompts,
	ReplicatedStorage = folder,
	RunService = {
		BindToRenderStep = function(_, _, _, run)
			step = run
		end,
	},
	TextChatService = {
		FindFirstChildOfClass = function(_, class)
			return if class == "ChatInputBarConfiguration" then chat else nil
		end,
	},
	UserInputService = input,
}
local MouseLock = luau.load(luau.compile(fs.readFile("src/client/MouseLock.luau")), {
	debugName = "MouseLock",
	environment = {
		Enum = Enums,
		game = {
			GetService = function(_, name)
				return assert(services[name], name)
			end,
		},
		require = function(module)
			return module
		end,
		script = { Parent = folder },
		workspace = {
			CurrentCamera = camera,
			WaitForChild = function()
				return mechs
			end,
		},
	} :: any,
})()
MouseLock.start()

local function isHeld(): boolean
	step()
	local held = MouseLock.isHeld()
	assert((input.MouseBehavior == "LockCenter") == held, "the mouse isn't where the game thinks it is")
	assert(input.MouseIconEnabled ~= held, "the cursor shows while the mouse steers, or is gone while it is needed")
	return held
end
assert(isHeld(), "driving a mech doesn't hold the mouse")
-- Roblox's own camera lets go of it in between.
input.MouseBehavior = "Default"
assert(isHeld(), "the mouse gets away from the middle")

-- Each of these needs the cursor, and the mouse steers again afterward.
local function frees(what: string, set: (on: boolean) -> ())
	set(true)
	assert(not isHeld(), `the mouse is still held with {what}`)
	set(false)
	assert(isHeld(), `the mouse doesn't steer again after {what}`)
end
for _, name in { "AdminScreen", "HangarMenu", "InviteButton", "RevealScreen", "Tablet", "Wheel" } do
	frees(name, function(on)
		open[name] = on
	end)
end
-- The buttons on the match results need the cursor, also for a winner who still sits in their mech.
frees("the match results", function(on)
	open.results = on
end)
frees("the builder", function(on)
	prompts.Enabled = not on
	camera.CameraType = if on then "Scriptable" else "Custom"
end)
frees("Roblox's menu", function(on)
	gui.MenuIsOpen = on
end)
frees("a text box of the game", function(on)
	typing = on
end)
-- Roblox's own chat isn't one of the game's text boxes (Studio, 2026-12-26: the cursor stayed locked while typing in it).
frees("the chat", function(on)
	chat.IsFocused = on
end)
frees("the cursor key", function(on)
	alt = on
	step()
	-- The line that names the key stays while it is held. Otherwise SKIP below it moves away from the cursor.
	assert(MouseLock.steers(), "the game forgets that the mouse steers while the key is held")
end)
frees("a touch screen", function(on)
	input.PreferredInput = if on then "Touch" else "Mouse"
end)
frees("a gamepad", function(on)
	input.PreferredInput = if on then "Gamepad" else "Mouse"
end)
frees("the player on foot next to their mech", function(on)
	piloted = not on
end)
frees("no mech", function(on)
	present = not on
end)

-- The builder holds the mouse in its own way, and this must not take it back.
alt = true
step()
input.MouseBehavior = "LockCenter"
step()
assert(input.MouseBehavior == "LockCenter", "it lets go of a mouse that something else holds")

-- The real INVITE button knows whether Roblox's window is open, also when Roblox never says that it closed.
local runs: { [string]: (...any) -> () } = {}
local function event(name: string): any
	return {
		Connect = function(_, run)
			runs[name] = run
		end,
	}
end
local canPrompt = true
local around: { [string]: any } = {
	FriendBonus = { PER_FRIEND = 10, MOST = 50, ATTRIBUTE = "Friends", percent = tostring },
	HangarMenu = {
		create = function()
			return { toggle = { Activated = event("press") }, update = function() end }
		end,
		note = function() end,
	},
	ShopUi = { colors = {} },
	Track = { screen = function() end },
}
local place: any = {}
function place:WaitForChild(name)
	return around[name] or self
end
local InviteButton = luau.load(luau.compile(fs.readFile("src/client/InviteButton.luau")), {
	debugName = "InviteButton",
	environment = {
		Enum = { UserInputType = { MouseButton1 = "Left" } },
		Instance = {
			new = function()
				return {}
			end,
		},
		game = {
			GetService = function(_, name)
				local known: { [string]: any } = {
					Players = { LocalPlayer = { UserId = 7, GetAttribute = function() end } },
					ReplicatedStorage = place,
					SocialService = {
						CanSendGameInviteAsync = function()
							return true
						end,
						PromptGameInvite = function()
							assert(canPrompt, "Roblox can't open the window")
						end,
						GameInvitePromptClosed = event("closed"),
					},
					UserInputService = { InputBegan = event("click") },
				}
				return assert(known[name], name)
			end,
		},
		math = math,
		pcall = pcall,
		require = function(module)
			return module
		end,
		script = { Parent = place },
		task = { wait = coroutine.yield },
		tostring = tostring,
		type = type,
	} :: any,
})()
assert(coroutine.resume(coroutine.create(InviteButton.start)))
assert(not InviteButton.isOpen(), "the window to invite friends counts as open before anyone opened it")
runs.press()
runs.click({ UserInputType = "Left" }, true)
assert(InviteButton.isOpen(), "a click into the window to invite friends locks the mouse")
runs.closed()
assert(not InviteButton.isOpen(), "the mouse stays free after the window to invite friends closed")
runs.press()
runs.click({ UserInputType = "Left" }, false)
assert(not InviteButton.isOpen(), "the mouse stays free forever if Roblox never says that the window closed")
canPrompt = false
runs.press()
assert(not InviteButton.isOpen(), "the mouse is free for a window that never opened")
print("ok: the mouse steers the view of a driven mech, and is free for everything that needs a cursor")

--!strict
-- A player who plugs in at their dock sees their mech. On 2026-12-24 the camera of every new player ended up behind the
-- board and the beams at the back of the dock, and they saw only a grey wall. The numbers are from that playtest and
-- from the size of the dock's pieces in models/map/dock.py.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local function make(name: string, class: string, children: { any }): any
	local made: any = { Name = name, LocalTransparencyModifier = 0 }
	for _, child in children do
		child.Parent = made
	end
	made.IsA = function(_, wanted)
		return wanted == class
	end
	made.GetChildren = function()
		return children
	end
	made.FindFirstChild = function(_, wanted)
		for _, child in children do
			if child.Name == wanted then
				return child
			end
		end
		return nil
	end
	made.WaitForChild = made.FindFirstChild
	made.IsDescendantOf = function(self, of)
		local at = self.Parent
		while at and at ~= of do
			at = at.Parent
		end
		return at ~= nil
	end
	return made
end

-- A dock with its middle at `ground`, and its back frame among its other pieces.
local function dock(name: string, ground: any): any
	local spot = make("MechSpot", "BasePart", {})
	spot.CFrame = ground
	local pieces = {}
	for _, piece in { "DockSpine Primary", "DockSpine Glow", "DockDecks Secondary", "DockLift Primary" } do
		table.insert(pieces, make(piece, "BasePart", {}))
	end
	return make(name, "Model", { spot, make("Frame", "Folder", pieces) })
end

-- Docks stand in a ring, so each one is turned.
local FIRST = CFrame.new(3000, 5, 400) * CFrame.Angles(0, 0.7, 0)
local SECOND = CFrame.new(2900, 5, 900) * CFrame.Angles(0, 0.9, 0)
local first, second = dock("Dock01", FIRST), dock("Dock02", SECOND)
local root = make("Root", "BasePart", {})
local mechs = make("Mechs", "Folder", { make("1", "Model", { root }) })
local humanoid = make("Humanoid", "Humanoid", {})
local ring = make("HangarRing", "Folder", { make("Docks", "Folder", { first, second }) })
local camera: any = {}
local world = make("Workspace", "Workspace", { make("SoloYard", "Folder", { ring }), mechs })
world.CurrentCamera = camera

local frame: () -> () = function() end
luau.load(luau.compile(fs.readFile("src/client/DockView.luau")), {
	debugName = "DockView",
	environment = {
		workspace = world,
		game = {
			GetService = function()
				return {
					PreRender = {
						Connect = function(_, listener)
							frame = listener
						end,
					},
				}
			end,
		},
	},
})().start()

-- Looks from a place in the axes of the first dock, and checks which back frames are gone. The rest always shows.
local function look(what: string, subject: any, eye: any, isOpen: boolean)
	camera.CameraSubject, camera.CFrame = subject, FIRST * CFrame.new(eye)
	frame()
	for _, each in { first, second } do
		for _, piece in each:FindFirstChild("Frame"):GetChildren() do
			local isSpine = string.find(piece.Name, "Spine") ~= nil
			local hidden = if isOpen and isSpine and each == first then 1 else 0
			assert(
				piece.LocalTransparencyModifier == hidden,
				`{what}: {each.Name} {piece.Name} is {if hidden == 1 then "in the way" else "gone"}`
			)
		end
	end
end

look("in front of the mech", root, Vector3.new(0, 120, -104), false)
-- Where the playtest found the camera: between the hangar's back wall and the board, which reaches back to 88 studs.
look("behind a starter mech", root, Vector3.new(0, 131, 104), true)
look("behind a tall mech", root, Vector3.new(20, 147, 104), true)
look("among the beams", root, Vector3.new(-30, 125, 84), true)
-- From the side the way to the mech is free.
look("beside the back frame", root, Vector3.new(130, 120, 70), false)
look("behind the mech again", root, Vector3.new(0, 131, 104), true)
look("a pilot on foot behind the mech", humanoid, Vector3.new(0, 90, 73), false)
look("behind the mech once more", root, Vector3.new(0, 131, 104), true)
look("out in the hangar", root, Vector3.new(0, 131, -400), false)

-- A piece that arrives while the camera is there already is hidden too.
look("before it arrives", root, Vector3.new(0, 131, 104), true)
local late = make("DockSpine Accent", "BasePart", {})
late.Parent = first:FindFirstChild("Frame")
table.insert(first:FindFirstChild("Frame"):GetChildren(), late)
look("after it arrived", root, Vector3.new(0, 131, 104), true)

assert(
	string.find(fs.readFile("src/client/Main.client.luau"), 'WaitForChild("DockView")).start', 1, true),
	"nothing starts it"
)

print("ok: a pilot sees their mech in the dock")

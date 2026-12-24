--!strict
-- A loose piece of scrap right in front of the camera must not hide the fight: it turns see-through for as long as it is
-- in the way. Pieces at the side, small ones and those farther off stay. Runs the real src/client/ClearView.luau.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local ViewBlock = luau.load(fs.readFile("src/shared/ViewBlock.luau"), {
	debugName = "ViewBlock",
	environment = setmetatable({ Vector3 = roblox.Vector3 }, { __index = getfenv() }),
})()
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- The camera looks along -Z. At 90 degrees, it sees 10 studs to each side at a distance of 10.
local EYE: any = CFrame.new(0, 100, 0)
local function share(x: number, y: number, z: number, wide: number, high: number, deep: number): (number, boolean)
	local frame: any, size: any = CFrame.new(x, y, z), Vector3.new(wide, high, deep)
	return ViewBlock.share(EYE, 90, 1, ViewBlock.NEAR, frame, size)
end
local covered, isMiddle = share(0, 100, -10, 200, 200, 1)
assert(covered == 1 and isMiddle, "a wall in front of the camera covers all of the screen")
covered, isMiddle = share(0, 0, -10, 200, 200, 1)
assert(covered == 0.5 and isMiddle, `a wall up to the middle covers half of the screen, not {covered}`)
covered, isMiddle = share(100, 100, -10, 190, 200, 1)
assert(covered > 0.2 and not isMiddle, "a piece at the side doesn't reach the middle")
assert(not ViewBlock.hides(covered, isMiddle, false), "a piece at the side gives way")
assert(share(0, 100, 10, 200, 200, 1) == 0, "a piece behind the camera covers the screen")
assert(share(0, 100, -70, 200, 200, 1) == 0, "a piece past 60 studs counts")
-- A piece at the edge of giving way doesn't flicker.
assert(ViewBlock.hides(0.2, true, false) and not ViewBlock.hides(0.15, true, false))
assert(ViewBlock.hides(0.15, true, true) and not ViewBlock.hides(0.05, true, true))

local function signal(): any
	local run: any = nil
	return {
		Connect = function(_, with: any)
			run = with
		end,
		fire = function(...: any)
			run(...)
		end,
	}
end
local function part(at: any, size: any): any
	local item: any
	item = {
		Position = at,
		CFrame = CFrame.new(at),
		Size = size,
		Transparency = 0,
		LocalTransparencyModifier = 0,
		IsA = function(_, class: string)
			return class == "BasePart"
		end,
		IsDescendantOf = function()
			return true
		end,
		FindFirstAncestor = function() end,
		GetDescendants = function()
			return {}
		end,
	}
	return item
end
-- Where a playtest saw a black sheet cover almost half of the screen: the camera, the sheet and its size.
local sheet = part(Vector3.new(2100, 78, 1204), Vector3.new(36, 11, 22))
local barrel = part(Vector3.new(2090, 82, 1180), Vector3.new(3, 5, 3))
local mech = part(Vector3.new(2093, 60, 1082), Vector3.new(10, 10, 10))
-- The box around the whole mech.
mech.Parent = {
	IsA = function()
		return true
	end,
	GetBoundingBox = function()
		return CFrame.new(2093, 82, 1082), Vector3.new(30, 40, 30)
	end,
}
local later = part(Vector3.new(2093, 82, 1200), Vector3.new(40, 40, 4))
local arena = {
	DescendantAdded = signal(),
	DescendantRemoving = signal(),
	GetDescendants = function()
		return { sheet, barrel }
	end,
}
local frames = signal()
local camera = {
	CFrame = CFrame.new(2093, 82, 1222),
	FieldOfView = 70,
	ViewportSize = roblox.Vector2.new(684, 559),
	CameraSubject = mech,
}
local world: { [string]: any } = {
	CurrentCamera = camera,
	ChildAdded = signal(),
	ChildRemoved = signal(),
	WaitForChild = function(self, name: string)
		return if name == "Arena" then arena else self
	end,
}
local clock = 100
local services: { [string]: any } = {
	RunService = { PreRender = frames },
	ReplicatedStorage = {
		WaitForChild = function(self, name: string)
			return if name == "ViewBlock" then ViewBlock else self
		end,
	},
}
local ClearView = luau.load(fs.readFile("src/client/ClearView.luau"), {
	debugName = "ClearView",
	environment = setmetatable({
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		Vector3 = roblox.Vector3,
		workspace = world,
		os = {
			clock = function()
				return clock
			end,
		},
		require = function(module: any)
			return module
		end,
	}, { __index = getfenv() }),
})()
ClearView.start()
local function run(seconds: number)
	for _ = 1, seconds * 60 do
		clock += 1 / 60
		frames.fire(1 / 60)
	end
end
run(0.5)
assert(sheet.LocalTransparencyModifier > 0.8, "the sheet still hides the fight")
assert(barrel.LocalTransparencyModifier == 0, "a small piece far off fades")
-- The mech drives on, and the camera with it.
camera.CFrame = CFrame.new(2093, 82, 1100)
run(1)
assert(sheet.LocalTransparencyModifier == 0, "the sheet stays see-through behind the camera")
-- The next match brings other pieces.
arena.DescendantRemoving.fire(sheet)
arena.DescendantAdded.fire(later)
camera.CFrame = CFrame.new(2093, 82, 1222)
run(0.5)
assert(later.LocalTransparencyModifier > 0.8, "a piece of the next match hides the fight")
assert(sheet.LocalTransparencyModifier == 0, "a piece that left the map still fades")
arena.DescendantRemoving.fire(later)

-- A leg that broke off lies in front of the camera for 6 seconds. Its model fades with it, and a piece of the model that
-- was hidden before stays hidden. Other parts in the world never fade.
local leg, other = part(Vector3.new(2093, 82, 1200), Vector3.new(20, 40, 20)), nil :: any
other = part(leg.Position, leg.Size)
leg.CollisionGroup, other.CollisionGroup = "Wrecks", "Default"
local model, farModel = part(leg.Position, leg.Size), part(leg.Position, leg.Size)
farModel.LocalTransparencyModifier = 1
leg.GetDescendants = function()
	return { model, farModel }
end
world.ChildAdded.fire(leg)
world.ChildAdded.fire(other)
run(0.5)
assert(leg.LocalTransparencyModifier > 0.8 and model.LocalTransparencyModifier > 0.8, "a broken leg hides the fight")
assert(farModel.LocalTransparencyModifier == 1, "a hidden piece shows while its leg fades")
assert(other.LocalTransparencyModifier == 0, "a part that didn't break off a mech fades")
-- The leg rolls away.
leg.Position, leg.CFrame = Vector3.new(2293, 82, 1200), CFrame.new(2293, 82, 1200)
run(1)
assert(model.LocalTransparencyModifier == 0, "the leg stays see-through after it rolled away")
assert(farModel.LocalTransparencyModifier == 1, "a hidden piece shows after its leg came back")
world.ChildRemoved.fire(leg)
world.ChildRemoved.fire(other)

-- In Studio, a pipe at the edge of the view faded, came back and faded again within half a second while the camera turned.
-- A piece never turns back halfway through a fade like that.
local pipe = part(Vector3.new(2093, 82, 1200), Vector3.new(40, 40, 4))
arena.DescendantAdded.fire(pipe)
run(0.5)
for _ = 1, 4 do
	camera.CFrame = CFrame.new(2093, 82, 1190)
	run(0.25)
	assert(pipe.LocalTransparencyModifier > 0.8, "a piece at the edge of the view flickers")
	camera.CFrame = CFrame.new(2093, 82, 1222)
	run(0.25)
end
camera.CFrame = CFrame.new(2093, 82, 1190)
run(1)
assert(pipe.LocalTransparencyModifier == 0, "the pipe stays see-through")
arena.DescendantRemoving.fire(pipe)
camera.CFrame = CFrame.new(2093, 82, 1222)

-- Small pieces, none of them a tenth of the screen. One at the edge of the mech stays, but not three that hide half of it.
local over = part(Vector3.new(2093, 85, 1202), Vector3.new(14, 3, 1))
local under = part(Vector3.new(2093, 79, 1204), Vector3.new(14, 3, 1))
local beside = part(Vector3.new(2090, 82, 1206), Vector3.new(4, 14, 1))
arena.DescendantAdded.fire(over)
run(0.5)
assert(over.LocalTransparencyModifier == 0, "a small piece at the edge of the mech fades")
arena.DescendantAdded.fire(under)
arena.DescendantAdded.fire(beside)
run(0.5)
for _, piece in { over, under, beside } do
	assert(piece.LocalTransparencyModifier > 0.8, "small pieces hide the mech together")
end
for _, piece in { over, under, beside } do
	arena.DescendantRemoving.fire(piece)
end

arena.DescendantAdded.fire(later)
run(0.5)
-- On foot in the hangar, everything is solid again.
camera.CameraSubject = {
	IsA = function()
		return false
	end,
} :: any
run(0.5)
assert(later.LocalTransparencyModifier == 0, "the piece stays see-through after the fight")

print("ok: scrap in front of the camera gives way")

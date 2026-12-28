-- The shop's 3D pictures show their thing whole in a tall tile too, also when the tile gets its size only after the
-- picture, or changes it when the player turns the device. Runs the real src/client/PartPreview.luau.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local ViewFit = require("../src/shared/ViewFit")

local function signal(): any
	local handlers: { () -> () } = {}
	return {
		Connect = function(_, run)
			table.insert(handlers, run)
			return {
				Disconnect = function()
					table.remove(handlers, table.find(handlers, run) :: number)
				end,
			}
		end,
		Once = function(_, run)
			table.insert(handlers, run)
		end,
		fire = function()
			for _, run in table.clone(handlers) do
				run()
			end
		end,
	}
end

local modules: { [string]: any } = {
	ViewFit = ViewFit,
	Parts = { jobs = {}, list = {} },
	Pictures = { show = function() end, done = function() end },
}
local shared: any = {}
function shared.WaitForChild(self, name: string)
	return if name == "Shared" then self else name
end
local PartPreview = luau.load(luau.compile(fs.readFile("src/client/PartPreview.luau")), {
	environment = setmetatable({
		game = {
			GetService = function()
				return shared
			end,
		},
		script = { Parent = shared },
		require = function(name: string): any
			return modules[name] or {}
		end,
		Instance = {
			new = function()
				return { Destroying = signal() }
			end,
		},
		CFrame = roblox.CFrame,
		Vector3 = roblox.Vector3,
	}, { __index = getfenv() }),
})()

local resized = signal()
local children: { any } = {}
local view: any = {
	AbsoluteSize = roblox.Vector2.zero,
	Size = roblox.UDim2.fromScale(1, 1),
	SetAttribute = function() end,
	GetAttribute = function() end,
	GetPropertyChangedSignal = function(_, name: string)
		assert(name == "AbsoluteSize")
		return resized
	end,
	GetChildren = function()
		return {}
	end,
	FindFirstChildOfClass = function()
		return children[1]
	end,
}
local size = roblox.Vector3.new(16, 20, 60)
children[1] = {
	GetBoundingBox = function()
		return roblox.CFrame.identity, size
	end,
}

-- The furthest any corner gets from the middle of the picture, where 1 is its edge.
local function reach(): number
	local camera = view.CurrentCamera
	local tall = math.tan(math.rad(camera.FieldOfView / 2))
	local aspect = view.AbsoluteSize.X / view.Size.X.Scale / view.AbsoluteSize.Y
	local most = 0
	for corner = 0, 7 do
		local point = size
			* roblox.Vector3.new(
				if corner % 2 == 0 then 0.5 else -0.5,
				if corner // 2 % 2 == 0 then 0.5 else -0.5,
				if corner // 4 == 0 then 0.5 else -0.5
			)
		local seen = camera.CFrame:PointToObjectSpace(point)
		most = math.max(most, math.abs(seen.X) / (-seen.Z * tall * aspect), math.abs(seen.Y) / (-seen.Z * tall))
	end
	return most
end

PartPreview.put(view, "gun", children[1])
-- The tile is laid out after its picture: the tall one of the shop's deal on an iPad held upright.
for _, room in { { 425, 1015 }, { 600, 300 }, { 174, 425 } } do
	view.AbsoluteSize = roblox.Vector2.new(room[1], room[2])
	resized.fire()
	assert(reach() <= 1, `cut off in a tile of {room[1]} x {room[2]}: {reach()}`)
end
-- The window on a shop card is bigger than the card, which cuts off its sides.
view.Size = roblox.UDim2.fromScale(1.24, 1.24)
view.AbsoluteSize = roblox.Vector2.new(1.24 * 174, 1.24 * 425)
resized.fire()
assert(reach() <= 1, `cut off by the card: {reach()}`)
view.Size = roblox.UDim2.fromScale(1, 1)
-- A tile that changes its shape while its part turns keeps the angle it is at.
PartPreview.aim(view, 2)
local look = view.CurrentCamera.CFrame.LookVector
view.AbsoluteSize = roblox.Vector2.new(300, 600)
resized.fire()
assert((view.CurrentCamera.CFrame.LookVector - look).Magnitude < 1e-6, "the part jumps to another side")
view.CurrentCamera.Destroying.fire()
view.CurrentCamera = nil
resized.fire()
print("ok: a part's picture is whole in a tile of any shape")

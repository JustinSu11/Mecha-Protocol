-- Which lobbed shells a player sees, played through the client's code. Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local function nothing() end

-- What the code put into the world.
local workspace: { [string]: any } = {}
local shown: { [string]: any } = {}
local function new(class: string): any
	local made: any = { ClassName = class }
	function made:PivotTo(at)
		self.at = at
	end
	function made:GetPivot()
		return self.at
	end
	return setmetatable({}, {
		__index = made,
		__newindex = function(_, key, value)
			made[key] = value
			if key == "Parent" and value == workspace then
				shown[made.Name] = made
			elseif key == "Parent" and class == "SurfaceGui" then
				shown.Circle = made
			end
		end,
	})
end
workspace.CurrentCamera = { CFrame = CFrame.new(0, 50, 0) }
workspace.FindFirstChild = nothing
workspace.Raycast = function(_, from, way)
	-- Flat ground at 0.
	return { Position = Vector3.new(from.X, 0, from.Z), Normal = Vector3.yAxis, Distance = way.Magnitude }
end

local values = setmetatable({}, {
	__index = function()
		return function() end
	end,
})
local stubs: { [string]: any } = {
	Barrel = { mouth = nothing, pipe = nothing, isThin = nothing },
	Bursts = {
		isOwn = function(gun)
			return gun.isOwn
		end,
		trail = nothing,
		flash = nothing,
	},
	GameSounds = { play = nothing },
	Lob = luau.load(fs.readFile("src/shared/Lob.luau"), { environment = { Vector3 = Vector3 } })(),
}
local folder = {
	WaitForChild = function(_, name)
		return name
	end,
}
local services: { [string]: any } = {
	GuiService = { ReducedMotionEnabled = false },
	Players = { LocalPlayer = { UserId = 1, GetAttribute = nothing } },
	ReplicatedStorage = {
		WaitForChild = function()
			return folder
		end,
		FindFirstChild = nothing,
	},
	RunService = {},
}
local Shells = luau.load(fs.readFile("src/client/Shells.luau"), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = { Parent = folder },
		require = function(name)
			return stubs[name] or (require)(`../src/shared/{name}`)
		end,
		workspace = workspace,
		Instance = { new = new },
		RaycastParams = {
			new = function()
				return {}
			end,
		},
		Enum = roblox.Enum,
		CFrame = CFrame,
		Vector3 = Vector3,
		Vector2 = values,
		UDim = values,
		UDim2 = values,
		Color3 = values,
		ColorSequence = values,
		NumberSequence = values,
		os = { clock = os.clock },
		task = { delay = nothing },
	},
})()

local fired = 0
-- Whether a mortar's shell and the mark where it lands show, from a camera at 0. Each one lands on a spot of its own,
-- because the shells of one salvo share a mark.
local function lobs(distance: number, isOwn: boolean): (boolean, boolean)
	table.clear(shown)
	fired += 1
	local gun = { Name = "JunkMortar", isOwn = isOwn }
	Shells.show({ gun = gun, from = Vector3.zero, to = Vector3.new(fired * 5, 0, -distance), lands = 3 }, 3)
	return shown.Shell ~= nil, shown.LandingMark ~= nil
end
-- Mortars reach 3,000 studs, and players see where their own shells go. Those of others show up to 1,500.
for _, distance in { 400, 1400, 2000, 3000 } do
	for _, isOwn in { true, false } do
		local shell, mark = lobs(distance, isOwn)
		local shows = isOwn or distance <= 1500
		assert(shell == shows, `Own: {isOwn}, {distance} studs away: the shell shows: {shell}`)
		assert(mark == shows, `Own: {isOwn}, {distance} studs away: the mark shows: {mark}`)
		-- Roblox hides a SurfaceGui from its MaxDistance on, and 0 is no limit.
		if mark then
			local most = shown.Circle.MaxDistance
			assert(most == 0 or most > distance, `Roblox hides a mark {distance} studs away from {most}`)
		end
	end
end
print("ok: players see their own shells as far as their mortars reach, and those of others up to 1,500 studs")

-- The bubble around a mech in a fight shows while its shield holds. The client's own code runs here on stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local function signal(): any
	local new: any = { runs = {} }
	function new.Connect(_, run)
		table.insert(new.runs, run)
		return { Disconnect = function() end }
	end
	function new.fire(...)
		for _, run in new.runs do
			run(...)
		end
	end
	return new
end

local measured, bubbles = 0, 0
local latest: any = nil
local values: { [string]: any } = { Shield = 300, Armed = true }
local changed: { [string]: any } = {}
local mech: any = { Name = "8", Parent = true, PrimaryPart = { CFrame = roblox.CFrame.new() } }
for _, name in { "ChildAdded", "ChildRemoved", "AncestryChanged" } do
	mech[name] = signal()
end
function mech.IsA()
	return true
end
function mech.GetAttribute(_, name)
	return values[name]
end
function mech.GetAttributeChangedSignal(_, name)
	changed[name] = changed[name] or signal()
	return changed[name]
end
function mech.GetPropertyChangedSignal()
	return signal()
end
-- A flat mech, as deep as it is wide.
local blocks: { any } = {}
for _, x in { -45, 45 } do
	for _, z in { -45, 45 } do
		-- Two of them are turned.
		local at = roblox.CFrame.new(x, 0, z) * roblox.CFrame.Angles(0, if x > 0 then math.pi / 2 else 0, 0)
		local block: any = { CFrame = at, Position = at.Position, Size = roblox.Vector3.new(10, 10, 10) }
		function block.IsA()
			return true
		end
		table.insert(blocks, block)
	end
end
function mech.GetChildren()
	return blocks
end
function mech.GetBoundingBox()
	measured += 1
	return roblox.CFrame.new(), roblox.Vector3.new(100, 10, 100)
end
local function set(name: string, value: any)
	values[name] = value
	changed[name].fire()
end

local function newBubble(): any
	bubbles += 1
	latest = {
		Destroy = function()
			bubbles -= 1
		end,
		FindFirstChild = function(self)
			return self.lines
		end,
	}
	return latest
end
local Instances = {
	new = function(class: string)
		return if class == "Part" then newBubble() else {}
	end,
}
-- The mesh of the ball is 2 studs wide, and the one of the lines on it a tiny bit less.
local hasMeshes, rounded = false, 0
local loaded: any = nil
local function copy(name: string): any
	if not hasMeshes then
		return nil
	elseif name == "ShieldBall" then
		return newBubble()
	end
	assert(name == "ShieldLines")
	latest.lines = {
		Size = roblox.Vector3.one * 1.99,
		IsA = function()
			return true
		end,
	}
	return latest.lines
end
local render = signal()
local camera = { CFrame = roblox.CFrame.new() }
local shattered: { { hit: any, always: boolean? } } = {}
local touched: { { way: any, reach: number, always: boolean? } } = {}
local now = 0
local modules: { [string]: any } = {
	Barrel = {},
	Bubble = require("../src/shared/Bubble"),
	EachChild = require("../src/client/EachChild"),
	EffectMeshes = {
		start = function(whenLoaded)
			loaded = whenLoaded
		end,
		copy = copy,
	},
	Honeycombs = {
		shatter = function(_, bubble, hit, always)
			table.insert(shattered, { hit = hit, always = always })
			bubble:Destroy()
		end,
		touch = function(_, way, reach, always)
			table.insert(touched, { way = way, reach = reach, always = always })
		end,
	},
	Parts = {},
	Round = {
		keep = function()
			rounded += 1
		end,
	},
}
local folder = {
	WaitForChild = function(_, name)
		return name
	end,
}
local services: { [string]: any } = {
	Players = { LocalPlayer = { UserId = 7 } },
	RunService = { PreRender = render },
	ReplicatedStorage = {
		WaitForChild = function()
			return folder
		end,
	},
}
local mechs = {
	ChildAdded = signal(),
	ChildRemoved = signal(),
	GetChildren = function()
		return { mech }
	end,
}
local environment = {
	game = {
		GetService = function(_, name)
			return services[name]
		end,
	},
	script = { Parent = folder },
	workspace = {
		CurrentCamera = camera,
		WaitForChild = function()
			return mechs
		end,
	},
	require = function(name)
		return modules[name]
	end,
	Instance = Instances,
	Color3 = roblox.Color3,
	Vector3 = roblox.Vector3,
	Enum = roblox.Enum,
	os = {
		clock = function()
			return now
		end,
	},
}
local Shields = luau.load(fs.readFile("src/client/Shields.luau"), {
	environment = setmetatable(environment, { __index = getfenv() }),
})()

Shields.start()
assert(bubbles == 1, "A mech whose shield holds has no bubble")
-- No corner of a mech sticks out of its shield, and the bubble isn't much bigger than it has to be.
local corner = roblox.Vector3.new(50, 5, 50).Magnitude
local radius = latest.Size.X / 2
assert(radius > corner and radius < corner * 1.1, `A mech that reaches {corner} studs has a bubble of {radius}`)
assert(rounded == 1, "Roblox's own ball shows its corners")
-- Once the meshes have loaded, a smooth ball with lines on it takes the place of Roblox's ball, also on a mech that was
-- there before them.
hasMeshes = true
loaded()
assert(bubbles == 1 and latest.lines and rounded == 1, "A bubble from before the meshes had loaded has no honeycomb")
set("Shield", 0)
assert(bubbles == 0, "The bubble outlived the shield")
assert(#shattered == 1 and not shattered[1].hit, "A shield that broke didn't shatter")
loaded()
assert(bubbles == 0, "A shield that broke gets its bubble back too early")

-- A broken shield that refills gets its bubble back. While it grows, the mech isn't measured again and again: with 32
-- big mechs, that would cost frames.
measured = 0
for left = 15, 300, 15 do
	set("Shield", left)
	assert(bubbles == 1, "A shield that refills has no bubble")
end
assert(measured == 1, `The mech was measured {measured} times while its shield refilled`)
assert(rounded == 1 and latest.lines.Parent == latest, "The bubble has no honeycomb")
assert(math.abs(latest.lines.Size.X / latest.Size.X - 0.995) < 0.001, "The honeycomb doesn't fit its ball")
-- The lines fade out before they are so thin that they flicker.
local function clearAt(distance: number): number
	latest.lines.Position = roblox.Vector3.new(0, 0, distance)
	render.fire()
	return latest.lines.Transparency
end
assert(clearAt(100) == 0 and clearAt(400) == 0 and clearAt(650) == 1 and clearAt(3000) == 1)
assert(clearAt(500) > 0 and clearAt(500) < clearAt(600), "The lines vanish at once")

-- Justin picked on 2026-12-25 that a few tiles light up around each hit, and that all of them shatter at the end. They
-- start where the last hit was. A machine gun's small shots light up fewer than a cannon.
local east, west = { at = nil, normal = roblox.Vector3.xAxis }, { at = nil, normal = -roblox.Vector3.xAxis }
Shields.light(mech, east, true, false)
Shields.light(mech, west, false, true)
assert(#touched == 2 and touched[1].reach < touched[2].reach, "A small shot lights up as much as a big one")
assert(touched[2].reach < 0.5, "A hit lights up the whole bubble")
set("Shield", 0)
assert(#shattered == 2 and (shattered[2].hit - west.normal).Magnitude < 1e-6, "It doesn't shatter from the last hit")
-- Players see what their own shots do however far away it is.
assert(touched[2].always and shattered[2].always, "The player's own hits on a shield don't show from afar")
assert(not touched[1].always, "The hits of others on a shield show from any distance")
Shields.light(mech, east, false, false)
assert(#touched == 2, "A hit lights up a bubble that is gone")
set("Shield", 300)
now += 60
set("Shield", 0)
assert(#shattered == 3 and not shattered[3].hit, "It shatters from a hit that was a minute ago")
assert(not shattered[3].always, "A shield that others broke shows from any distance")
set("Shield", 300)

set("Cloaked", true)
assert(bubbles == 0, "The bubble gives a cloaked mech away")
set("Shield", 200)
assert(bubbles == 0, "A hit shows the bubble of a cloaked mech")
set("Cloaked", nil)
assert(bubbles == 1)
set("Armed", false)
assert(bubbles == 0, "The hangar shows a bubble")
assert(#shattered == 3, "A shield shatters that didn't break")
print(
	"ok: the bubble shows while a shield holds, shatters when it breaks, comes back when it refills, and is measured once"
)

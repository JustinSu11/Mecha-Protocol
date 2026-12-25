-- Runs the belts of the remade tracks with the real client code. At any distance the links form a closed
-- loop, without gaps or jumps over 0.1 studs, and the wheels turn with the ground.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Fork = require("../src/shared/Fork")
local Gait = require("../src/shared/Gait")
local LegSkin = require("../src/shared/LegSkin")
local Parts = require("../src/shared/Parts")
local Recoil = require("../src/shared/Recoil")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local MOST = 0.1

-- What models/kit/studio.py writes for the models: where each row of links has its pivot, whether it runs backward, and one
-- link in studs, in radians and on the ground. Then how wide the wheels are where the belt lies on them.
local TRACKS = {
	JunkTrack = {
		belts = {
			{ y = 3.0, z = 16.0, back = false, slide = 2.9091, turn = 0, pitch = 2.9091 },
			{ y = -3.0, z = -16.0, back = false, slide = 0, turn = 0.4488, pitch = 2.9091 },
			{ y = -9.0, z = -16.0, back = true, slide = 2.9091, turn = 0, pitch = 2.9091 },
			{ y = -3.0, z = 16.0, back = true, slide = 0, turn = 0.4488, pitch = 2.9091 },
		},
		wheels = { 12, 12, 5.4, 5.4 },
	},
	SalvageTrack = {
		belts = {
			{ y = 2.5948, z = 15.968, back = false, slide = 2.6613, turn = 0, pitch = 2.6613 },
			{ y = -3.3932, z = -15.968, back = false, slide = 0, turn = 0.4488, pitch = 2.6613 },
			{ y = -9.3812, z = -15.968, back = true, slide = 2.6613, turn = 0, pitch = 2.6613 },
			{ y = -3.3932, z = 15.968, back = true, slide = 0, turn = 0.4488, pitch = 2.6613 },
		},
		wheels = { 11.976, 11.976, 5.589, 5.589 },
	},
	StreetTrack = {
		belts = {
			{ y = 1.0967, z = 15.952, back = false, slide = 2.4542, turn = 0, pitch = 2.4542 },
			{ y = -4.0877, z = -15.952, back = false, slide = 0, turn = 0.5236, pitch = 2.4542 },
			{ y = -9.2721, z = -15.952, back = true, slide = 2.4542, turn = 0, pitch = 2.4542 },
			{ y = -4.0877, z = 15.952, back = true, slide = 0, turn = 0.5236, pitch = 2.4542 },
		},
		wheels = { 10.369, 10.369, 5.783, 5.783 },
	},
	RiotTrack = {
		belts = {
			{ y = 2.8246, z = 15.584, back = false, slide = 2.5973, turn = 0, pitch = 2.5973 },
			{ y = -3.0194, z = -15.584, back = false, slide = 0, turn = 0.4488, pitch = 2.5973 },
			{ y = -8.8634, z = -15.584, back = true, slide = 2.5973, turn = 0, pitch = 2.5973 },
			{ y = -3.0194, z = 15.584, back = true, slide = 0, turn = 0.4488, pitch = 2.5973 },
		},
		wheels = { 11.688, 11.688, 5.065, 5.065 },
	},
	MilitaryTrack = {
		belts = {
			{ y = 2.6676, z = 15.808, back = false, slide = 2.6347, turn = 0, pitch = 2.6347 },
			{ y = -2.8652, z = -15.808, back = false, slide = 0, turn = 0.4488, pitch = 2.6347 },
			{ y = -8.398, z = -15.808, back = true, slide = 2.6347, turn = 0, pitch = 2.6347 },
			{ y = -2.8652, z = 15.808, back = true, slide = 0, turn = 0.4488, pitch = 2.6347 },
		},
		wheels = { 11.066, 11.066, 5.138, 5.138 },
	},
	SiegeTrack = {
		belts = {
			{ y = 3.0689, z = 15.344, back = false, slide = 2.7898, turn = 0, pitch = 2.7898 },
			{ y = -2.877, z = -15.344, back = false, slide = 0, turn = 0.4488, pitch = 2.7898 },
			{ y = -8.8228, z = -15.344, back = true, slide = 2.7898, turn = 0, pitch = 2.7898 },
			{ y = -2.877, z = 15.344, back = true, slide = 0, turn = 0.4488, pitch = 2.7898 },
		},
		wheels = { 11.892, 11.892, 4.987, 4.987 },
	},
	WarlordTrack = {
		belts = {
			{ y = 3.5989, z = 15.522, back = false, slide = 2.587, turn = 0.0, pitch = 2.587 },
			{ y = -2.5771, z = -15.522, back = false, slide = 0, turn = 0.4488, pitch = 2.587 },
			{ y = -8.753, z = -15.522, back = true, slide = 2.587, turn = 0.0, pitch = 2.587 },
			{ y = -2.577, z = 15.522, back = true, slide = 0, turn = 0.4488, pitch = 2.587 },
		},
		wheels = { 12.352, 12.352 },
	},
	ColossusTrack = {
		belts = {
			{ y = 0.1958, z = 17.8178, back = false, slide = 2.5454, turn = 0.0, pitch = 2.5454 },
			{ y = -4.2097, z = -17.8178, back = false, slide = 0, turn = 0.5236, pitch = 2.5454 },
			{ y = -8.6152, z = -17.8178, back = true, slide = 2.5454, turn = 0.0, pitch = 2.5454 },
			{ y = -4.2097, z = 17.8178, back = true, slide = 0, turn = 0.5236, pitch = 2.5454 },
		},
		wheels = { 8.811, 8.811 },
	},
	GodTrack = {
		belts = {
			{ y = -0.4, z = 18.8, back = false, slide = 2.5067, turn = 0.0, pitch = 2.5067 },
			{ y = -4.6, z = -18.8, back = false, slide = 0, turn = 0.62832, pitch = 2.5067 },
			{ y = -8.8, z = -18.8, back = true, slide = 2.5067, turn = 0.0, pitch = 2.5067 },
			{ y = -4.6, z = 18.8, back = true, slide = 0, turn = 0.62832, pitch = 2.5067 },
		},
		wheels = { 8.4, 8.4 },
	},
	CataclysmTrack = {
		belts = {
			{ y = 3.743, z = 16.2525, back = false, slide = 2.5004, turn = 0.0, pitch = 2.5004 },
			{ y = -2.6595, z = -16.2525, back = false, slide = 0, turn = 0.3927, pitch = 2.5004 },
			{ y = -9.062, z = -16.2525, back = true, slide = 2.5004, turn = 0.0, pitch = 2.5004 },
			{ y = -2.6595, z = 16.2525, back = true, slide = 0, turn = 0.3927, pitch = 2.5004 },
		},
		wheels = { 12.805, 12.805 },
	},
	ExtinctionTrack = {
		belts = {
			{ y = -1.1544, z = 16.9312, back = false, slide = 2.2575, turn = 0.0, pitch = 2.2575 },
			{ y = -5.0025, z = -16.9312, back = false, slide = 0, turn = 0.62832, pitch = 2.2575 },
			{ y = -8.8504, z = -16.9312, back = true, slide = 2.2575, turn = 0.0, pitch = 2.2575 },
			{ y = -5.0025, z = 16.9312, back = true, slide = 0, turn = 0.62832, pitch = 2.2575 },
		},
		wheels = { 7.696, 7.696 },
	},
	ForbiddenTrack = {
		belts = {
			{ y = 3.5139, z = 14.416, back = false, slide = 2.4027, turn = 0.0, pitch = 2.4027 },
			{ y = -2.0723, z = -14.416, back = false, slide = 0, turn = 0.3927, pitch = 2.4027 },
			{ y = -7.6585, z = -14.416, back = true, slide = 2.4027, turn = 0.0, pitch = 2.4027 },
			{ y = -2.0723, z = 14.416, back = true, slide = 0, turn = 0.3927, pitch = 2.4027 },
		},
		wheels = { 11.172, 11.172 },
	},
}

local animate: (mech: any, root: any, seconds: number) -> ()
local modules: { [string]: any } = {
	Fork = Fork,
	Gait = Gait,
	LegSkin = LegSkin,
	Pace = require("../src/shared/Pace"),
	Parts = Parts,
	Recoil = Recoil,
	Suspension = {},
	Stomp = { land = function() end },
	MechDrive = {
		grounded = function()
			return true
		end,
		isSkating = function()
			return false
		end,
		crouchDepth = function()
			return 0
		end,
		CROUCH_SHARE = 0.35,
		CROUCH_TIME = 0.3,
	},
	Nearby = {
		animate = function(run)
			animate = run
		end,
	},
	WorkingParts = {
		of = function(mech: any)
			return mech:GetChildren()
		end,
	},
}
local function named(name: string)
	return { module = name }
end
local folder = {
	WaitForChild = function()
		return {
			WaitForChild = function(_, name: string)
				return named(name)
			end,
		}
	end,
}
local Walk = luau.load(fs.readFile("src/client/Walk.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string): any
				return if name == "Players" then { LocalPlayer = { UserId = 1 } } else folder
			end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, name: string)
					return named(name)
				end,
			},
		},
		RaycastParams = {
			new = function()
				return {}
			end,
		},
		Enum = { RaycastFilterType = { Exclude = 1 } },
		workspace = {
			Raycast = function() end,
			WaitForChild = function()
				return { ChildRemoved = { Connect = function() end } }
			end,
		},
		require = function(module: { module: string })
			return assert(modules[module.module], module.module)
		end,
		Vector3 = Vector3,
		CFrame = CFrame,
	},
})()
Walk.start()

-- A joint as PartBlock makes it, and the link that Walk finds it by.
local function joint(rest: any, attributes: { [string]: number })
	local hold = {
		C0 = rest,
		Part1 = {
			Size = Vector3.one,
			GetAttribute = function(_, name: string)
				return attributes[name]
			end,
		},
		IsA = function(_, class: string)
			return class == "Weld"
		end,
		GetAttribute = function(_, name: string)
			return if name == "Rest" then rest else nil
		end,
	}
	return hold, {
		Value = hold,
		IsA = function(_, class: string)
			return class == "ObjectValue"
		end,
	}
end

-- Every link of the belt in order: its middle, and its front and rear edge.
type Link = { middle: any, front: any, rear: any, way: any }
local function linksOf(track, holds): { Link }
	local links = {}
	-- How far the belt is from the middle of a wheel.
	local radius = track.belts[1].y - track.belts[2].y
	local ends = track.belts[3].z - track.belts[1].z
	for index, belt in track.belts do
		local isRun = belt.slide > 0
		local count = if isRun then math.abs(ends) / belt.slide else math.pi / belt.turn
		assert(math.abs(count - math.round(count)) < 0.01, `Row {index} has {count} links`)
		-- As long as models/kit/remake.py makes them.
		local long = if isRun
			then math.max(belt.slide, (belt.slide + track.belts[2].turn * radius) / 2)
			else math.max(track.belts[1].slide, 2 * radius * math.tan(belt.turn / 2))
		for i = 0, math.round(count) - 1 do
			local at = holds[index].C0
				* (
					if isRun
						then CFrame.new(0, 0, -belt.slide * i)
						else CFrame.Angles(-belt.turn * i, 0, 0) * CFrame.new(0, radius, 0)
				)
			table.insert(links, {
				middle = at.Position,
				way = at.LookVector,
				front = at * Vector3.new(0, 0, -long / 2),
				rear = at * Vector3.new(0, 0, long / 2),
			})
		end
	end
	return links
end

local FRAME = 1 / 60
for id, track in TRACKS do
	assert(Parts.jobs[id] == "Track", id)
	local holds, children = {}, {}
	for index, belt in track.belts do
		local rest = CFrame.new(0, belt.y, belt.z) * CFrame.Angles(if belt.back then -math.pi else 0, 0, 0)
		holds[index], children[`Belt{index}`] =
			joint(rest, { BeltSlide = belt.slide, BeltTurn = belt.turn, BeltPitch = belt.pitch })
	end
	local wheels = {}
	for index, across in track.wheels do
		wheels[index], children[`Roller{index}`] = joint(CFrame.identity, { RollerDiameter = across })
	end
	local block = {
		Name = id,
		CFrame = CFrame.identity,
		IsA = function(_, class: string)
			return class == "BasePart"
		end,
		FindFirstChild = function(_, name: string)
			return children[name]
		end,
	}
	local bounce = {
		Transform = CFrame.identity,
		IsA = function(_, class: string)
			return class == "Motor6D"
		end,
	}
	local root = {
		CFrame = CFrame.identity,
		Position = Vector3.zero,
		AssemblyLinearVelocity = Vector3.zero,
		AssemblyAngularVelocity = Vector3.zero,
		Anchored = false,
		FindFirstChild = function(_, name: string)
			return if name == "Bounce" then bounce else nil
		end,
	}
	local mech = {
		Name = "1",
		PrimaryPart = root,
		GetChildren = function()
			return { block }
		end,
		GetAttribute = function()
			return nil
		end,
	}
	-- Drives ahead by this many studs in one frame.
	local function drive(studs: number)
		root.AssemblyLinearVelocity = Vector3.new(0, 0, -studs / FRAME)
		root.CFrame = CFrame.new(0, 0, -studs) * root.CFrame
		root.Position, block.CFrame = root.CFrame.Position, root.CFrame
		animate(mech, root, FRAME)
	end
	drive(0)
	local before = linksOf(track, holds)
	-- A step of 0.05 studs, over more than two links.
	local STEP = 0.05
	local widest, deepest, furthest, rolled = 0, 0, 0, 0
	local look = wheels[1].C0.LookVector
	for _ = 1, 120 do
		drive(STEP)
		local links = linksOf(track, holds)
		for index, link in links do
			local after = links[index % #links + 1]
			-- Along the belt. Below zero, the two overlap a little, like the hinge of a real one.
			local gap = (after.rear - link.front):Dot(link.way)
			widest, deepest = math.max(widest, gap), math.max(deepest, -gap)
			-- Where a link is now, some link was just before, no matter which one.
			local nearest = math.huge
			for _, old in before do
				nearest = math.min(nearest, (link.middle - old.middle).Magnitude)
			end
			furthest = math.max(furthest, nearest)
		end
		before = links
		local now = wheels[1].C0.LookVector
		rolled += math.acos(math.clamp(now:Dot(look), -1, 1))
		look = now
	end
	assert(widest < MOST, `{id} has a gap of {widest} studs between two links`)
	assert(deepest < 0.25, `Two links of {id} overlap by {deepest} studs`)
	assert(furthest < STEP + MOST, `A link of {id} jumped {furthest} studs in a step of {STEP}`)
	-- What lies on the ground stays where it is while the mech drives over it.
	local links, stood = linksOf(track, holds), root.CFrame.Position.Z
	local ground = {}
	for _, link in links do
		ground[link] = link.middle.Z + stood
	end
	drive(STEP)
	local slips = math.huge
	for _, link in linksOf(track, holds) do
		if math.abs(link.middle.Y - track.belts[3].y) < 0.01 then
			for _, z in ground do
				slips = math.min(slips, math.abs(link.middle.Z + root.CFrame.Position.Z - z))
			end
		end
	end
	assert(slips < 0.01, `The belt of {id} slips {slips} studs on the ground`)
	-- The end wheels turn as far as the belt runs over them.
	local radius = track.belts[1].y - track.belts[2].y
	assert(math.abs(rolled * radius - 120 * STEP) < MOST, `The wheel of {id} rolled {rolled * radius} studs over 6`)
	print(
		string.format(
			"%-14s %d links, widest gap %.3f, deepest overlap %.3f, furthest jump %.3f",
			id,
			#links,
			widest,
			deepest,
			furthest
		)
	)
end

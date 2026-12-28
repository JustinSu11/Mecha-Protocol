-- Plays the real client code of the showpieces ("Showpieces" in docs/DESIGN.md) with stand-ins for the game's services. The
-- tests of the lightning dragon and of the calm showpieces use it.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local ShowpieceStage = {}

local function thing(class: string): any
	local self = { ClassName = class, children = {}, attributes = {}, Enabled = true, LocalTransparencyModifier = 0 }
	local parent = nil
	local methods = {}
	function methods.IsA(_, name)
		return name == class
			or (name == "BasePart" and (class == "Part" or class == "MeshPart"))
			or (name == "Light" and (class == "PointLight" or class == "SpotLight"))
	end
	function methods.GetChildren()
		return table.clone(self.children)
	end
	function methods.GetDescendants()
		local all = {}
		for _, child in self.children do
			table.insert(all, child)
			for _, deeper in child:GetDescendants() do
				table.insert(all, deeper)
			end
		end
		return all
	end
	function methods.FindFirstChild(_, name)
		for _, child in self.children do
			if child.Name == name then
				return child
			end
		end
		return nil
	end
	function methods.FindFirstChildWhichIsA(_, name)
		for _, child in methods.GetDescendants() do
			if child:IsA(name) then
				return child
			end
		end
		return nil
	end
	function methods.GetAttribute(_, name)
		return self.attributes[name]
	end
	function methods.Clone()
		local made = thing(class)
		made.Name, made.Color, made.CFrame = self.Name, self.Color, self.CFrame
		made.Size = self.Size
		for _, child in self.children do
			local copy = child:Clone()
			copy.Parent = made
			if child == self.PrimaryPart then
				made.PrimaryPart = copy
			end
		end
		return made
	end
	function methods.Emit(_, count)
		self.emitted = (self.emitted or 0) + count
	end
	function methods.SetTextureOffset(object, offset)
		object.offset = offset
	end
	function methods.ClearAllChildren()
		table.clear(self.children)
	end
	function methods.Destroy(object)
		object.Parent = nil
	end
	return setmetatable({}, {
		__index = function(_, key)
			if key == "Parent" then
				return parent
			end
			return methods[key] or self[key]
		end,
		__newindex = function(object, key, value)
			if key ~= "Parent" then
				self[key] = value
				return
			end
			-- The workspace the code sees is a table around `stage.world`.
			value = if value and value.world then value.world else value
			if parent then
				table.remove(parent.children, table.find(parent.children, object))
			end
			parent = value
			if value then
				table.insert(value.children, object)
			end
		end,
	})
end

-- A camera at 0, 0, 0 and no mechs. The tests change `input` and `calm`.
function ShowpieceStage.new()
	local mechs, calm = thing("Folder"), { ReducedMotionEnabled = false }
	local stage = { input = "KeyboardAndMouse", calm = calm, clock = 0, mechs = mechs, isInPlace = true }
	local frames: { (number) -> () } = {}
	local modules = {
		WorkingParts = {
			of = function(mech)
				return mech:GetChildren()
			end,
		},
		-- tests/showpieces.luau tests how wheels are turned.
		Fork = {
			carrier = function(block)
				return block
			end,
			turn = function()
				return CFrame.new()
			end,
		},
	} :: { [string]: any }
	for _, name in
		{ "Detail", "EffectColor", "LightningDragon", "MechSize", "ShowpieceKit", "ShowpieceScenes", "Upright" }
	do
		modules[name] = require(`../src/shared/{name}`)
	end
	local folder = {}
	function folder.WaitForChild(_, name: string)
		return if modules[name] then { module = name } else folder
	end
	-- What is in PartModels, and how far under everything the ground is.
	stage.models, stage.ground = thing("Folder"), 20
	-- Where the game's code puts things of its own.
	stage.world = thing("Workspace")
	function folder.FindFirstChild(_, name: string)
		return if name == "PartModels" then stage.models else nil
	end
	-- What goes away later, with its seconds.
	stage.leaving = {} :: { [any]: number }
	local services = {
		Debris = {
			AddItem = function(_, item, seconds)
				stage.leaving[item] = seconds
			end,
		},
		GuiService = calm,
		ReplicatedStorage = folder,
		RunService = {
			PreRender = {
				Connect = function(_, run)
					table.insert(frames, run)
				end,
			},
		},
		UserInputService = setmetatable({}, {
			__index = function()
				return stage.input
			end,
		}),
	}
	local kinds = setmetatable({}, {
		__index = function(_, kind)
			return setmetatable({}, {
				__index = function(_, name)
					return if kind == "PreferredInput" then name else `{kind}.{name}`
				end,
			})
		end,
	})
	local function values(...)
		return { ... }
	end
	local environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = { Parent = folder },
		require = function(what)
			return modules[what.module]
		end,
		workspace = setmetatable({
			world = stage.world,
			CurrentCamera = { CFrame = CFrame.new(0, 0, 0) },
			Raycast = function(_, from, way)
				local down = from.Y + stage.ground
				return if down <= -way.Y
					then {
						Position = Vector3.new(from.X, -stage.ground, from.Z),
						Normal = Vector3.new(0, 1, 0),
						Distance = down,
					}
					else nil
			end,
			WaitForChild = function()
				return mechs
			end,
		}, { __index = stage.world }),
		os = {
			clock = function()
				return stage.clock
			end,
		},
		Random = {
			new = function()
				return {
					NextNumber = function(_, a, b)
						return a + (b - a) * math.random()
					end,
					NextInteger = function(_, a, b)
						return math.random(a, b)
					end,
					NextUnitVector = function()
						return Vector3.new(math.random() - 0.5, math.random() - 0.5, 0.1).Unit
					end,
				}
			end,
		},
		Instance = { new = thing },
		Enum = kinds,
		CFrame = setmetatable({ identity = CFrame.new() }, { __index = CFrame }),
		RaycastParams = {
			new = function()
				return {}
			end,
		},
		Vector3 = setmetatable({
			xAxis = Vector3.new(1, 0, 0),
			yAxis = Vector3.new(0, 1, 0),
			zAxis = Vector3.new(0, 0, 1),
			zero = Vector3.new(0, 0, 0),
			one = Vector3.new(1, 1, 1),
		}, { __index = Vector3 }),
		Vector2 = setmetatable({ zero = roblox.Vector2.new(0, 0) }, { __index = roblox.Vector2 }),
		Color3 = roblox.Color3,
		ColorSequence = { new = values },
		NumberSequence = { new = values },
		NumberSequenceKeypoint = { new = values },
		NumberRange = { new = values },
	}

	-- Starts a client module. Everything it asks for comes from src/shared, or was started before it.
	function stage.load(name: string)
		return luau.load(luau.compile(fs.readFile(`src/client/{name}.luau`)), {
			debugName = name,
			environment = environment,
		})()
	end
	-- The full models with bones, which tests/showpieces.luau tests. Each only exists while its part moves.
	local bonesOf: { [string]: { string } } = {}
	stage.new = thing
	-- The blocks that got finer meshes.
	stage.laid = {} :: { [any]: boolean }
	stage.crack = roblox.Color3.fromRGB(12, 34, 56)
	modules.FullSkin = {
		has = function(id: string)
			return stage.isInPlace and (bonesOf[id] ~= nil or stage.models:FindFirstChild(`{id}Full`) ~= nil)
		end,
		put = function(block)
			local full = thing("Model")
			for _, name in bonesOf[block.Name] do
				local bone = thing("Bone")
				bone.Name, bone.Transform, bone.Parent = name, CFrame.new(), full
			end
			local glow, cracks = thing("Folder"), thing("Part")
			glow.Name, cracks.Name, cracks.Color = "Glow", "Cracks", stage.crack
			cracks.Parent, glow.Parent = glow, full
			full.Name, full.Parent = "FullSkin", block
			return { skin = full, under = {}, over = {} }
		end,
		-- Only counts, because tests/showpieces.luau tests the finer meshes.
		lay = function(block, skin)
			stage.laid[block] = true
			return { skin = skin, under = {}, over = {} }
		end,
		take = function(cover)
			if cover.skin.Name == "FullSkin" then
				cover.skin:Destroy()
			end
			table.clear(stage.laid)
		end,
	}
	-- Nothing in these tests hangs on the left side of a mech, except a block that says so.
	modules.FullSkin.isLeft = function(block)
		return block.isLeft == true
	end
	-- The parts in these tests aren't painted.
	modules.FullSkin.paintLike = function() end
	modules.Showpieces = stage.load("Showpieces")

	-- A mech with only this part on it, whose full model has these bones and something that glows. Without bones, the full model has
	-- to be in `stage.models`.
	function stage.add(id: string, x: number, bones: { string })
		local mech, block, skin = thing("Model"), thing("Part"), thing("Model")
		block.Name, block.Position, block.CFrame = id, Vector3.new(x, 0, 0), CFrame.new(x, 0, 0)
		block.Size = Vector3.new(20, 8, 20)
		skin.Name, skin.PrimaryPart = "Skin", thing("Part")
		skin.PrimaryPart.Name, skin.PrimaryPart.CFrame, skin.PrimaryPart.Parent = "Root", block.CFrame, skin
		block.LocalTransparencyModifier = 0
		bonesOf[id] = if #bones > 0 then bones else nil
		skin.Parent, block.Parent, mech.Parent = block, mech, mechs
		return { mech = mech, block = block, skin = skin }
	end

	function stage.run(seconds: number, each: (() -> ())?)
		for _ = 1, seconds * 60 do
			stage.clock += 1 / 60
			for _, frame in frames do
				frame(1 / 60)
			end
			if each then
				each()
			end
		end
	end

	return stage
end

return ShowpieceStage

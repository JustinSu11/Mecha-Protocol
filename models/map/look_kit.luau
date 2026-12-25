--!nocheck
-- What bay_look.luau and yard_look.luau share: it loads the uploaded meshes and pictures of the hangar, and puts a piece where a list
-- from bay.py or yard_kit.py says. It has to lie next to them in Studio.
local AssetService = game:GetService("AssetService")

local V = Vector3.new

-- The walls' accents are orange and the machines yellow. The pictures say where, and this says which color.
local ORANGE, YELLOW = Color3.fromHex("#DC5412"), Color3.fromHex("#D9880C")

local LookKit = {}

-- One look: the pictures from bay_textures.py that are uploaded for it.
local function surface(ids, name)
	local made = ids[name]
	if not made then
		made = Instance.new("SurfaceAppearance")
		for map, property in
			{ Color = "ColorMap", Normal = "NormalMap", Rough = "RoughnessMap", Metal = "MetalnessMap" }
		do
			local id = ids[`{name}.{map}`]
			if id then
				made[property] = `rbxassetid://{id}`
			end
		end
		if ids[`{name}.Glow`] then
			made.EmissiveMaskContent = Content.fromAssetId(ids[`{name}.Glow`])
		end
	end
	return made
end

local function load(id)
	if typeof(id) == "Instance" then
		return id
	end
	for attempt = 1, 5 do
		local ok, part = pcall(function()
			return AssetService:CreateMeshPartAsync(Content.fromAssetId(id), {
				CollisionFidelity = Enum.CollisionFidelity.Box,
				RenderFidelity = Enum.RenderFidelity.Precise,
			})
		end)
		if ok then
			return part
		end
		task.wait(attempt * 2)
	end
	error(`mesh {id} could not be loaded`)
end

-- The pictures of the hangar by the name of their sheet. `ids` is models/assets.json. A look that isn't uploaded yet can come as an
-- Instance, to try it out.
function LookKit.looks(ids)
	local trim, marks, screens = surface(ids, "BayTrim"), surface(ids, "BayMarks"), surface(ids, "BayScreens")
	trim.AlphaMode, trim.Color, trim.EmissiveStrength = Enum.AlphaMode.TintMask, ORANGE, 2
	marks.AlphaMode, screens.EmissiveStrength = Enum.AlphaMode.Transparency, 1.2
	local machine = trim:Clone()
	machine.Color = YELLOW
	return {
		trim = trim,
		machine = machine,
		marks = marks,
		screens = screens,
		floor = surface(ids, "BayFloor"),
		yard = surface(ids, "YardGround"),
	}
end

-- One part for each mesh in `list.pieces`, to copy from. A mesh can come as an Instance too.
function LookKit.sources(list, ids, looks)
	local source = {}
	for name, piece in list.pieces do
		-- What shows from far away isn't made of mesh parts (yard_look.luau).
		if string.match(piece.sheet, "^far") then
			continue
		end
		local part = load(assert(ids[name], `no mesh for {name}`)):Clone()
		local off = (part.Size - V(table.unpack(piece.size))).Magnitude
		assert(off < 0.1, `the uploaded {name} is of another version: its size is {off} studs off`)
		part.Color = Color3.new(1, 1, 1)
		part.Material = Enum.Material.SmoothPlastic
		-- Roblox blends soft edges only when the part itself is a little see-through.
		if piece.sheet == "marks" then
			part.Transparency = 0.02
		end
		local look = looks[piece.sheet]:Clone()
		if piece.tint then
			look.Color = Color3.fromHex(piece.tint)
		end
		look.Parent = part
		source[name] = part
	end
	return source
end

-- The name of the piece that an item puts at bay `slot`: "Mark#1" is the first digit of its number.
function LookKit.name(item, slot)
	local two = string.format("%02d", slot)
	local name = string.gsub(item.piece, "#(%d)", function(digit)
		return string.sub(two, tonumber(digit), tonumber(digit))
	end)
	return name
end

-- A copy of a piece, placed in the axes `frame` as an item of the list's layout says. Nothing of it is solid.
function LookKit.place(source, list, item, frame, slot)
	local name = LookKit.name(item, slot)
	local mesh = source[name]
	local scale = item.scale or 1
	local stretch = V(scale * (item.wide or 1), scale, scale)
	local part = mesh:Clone()
	part.Name = name
	part.Anchored = true
	part.CanCollide, part.CanTouch, part.CanQuery = false, false, false
	part.Size = mesh.Size * stretch
	local at = frame * CFrame.new(item.at[1], item.at[2], item.at[3]) * CFrame.Angles(0, math.rad(item.turn), 0)
	if item.flat then
		at *= CFrame.Angles(-math.pi / 2, 0, 0)
	end
	part.CFrame = at * CFrame.new(V(table.unpack(list.pieces[name].middle)) * stretch)
	return part
end

return LookKit

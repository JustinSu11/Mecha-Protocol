--!strict
-- White primitives, tinted here. The shop can show these even without particles or bloom.
local Aura = {}
local V = Vector3.new
-- `core` is what glows at the crate's front: the Warden's cell, the clock, the customs seal and the stone.
local grades: { [string]: { level: number, color: string, core: Vector3 } } = {
	Warden = { level = 1, color = "ffb128", core = V(0, 3.2, 4.15) },
	Doomsday = { level = 2, color = "ff421b", core = V(0, 3.6, 4.85) },
	Contraband = { level = 3, color = "00ffbd", core = V(0, 3.45, 4.3) },
	Kingpin = { level = 4, color = "bf31ff", core = V(0, 2.55, 4.85) },
}
type Update = (CFrame, number, number, number, CFrame?) -> ()
function Aura.build(parent: Instance, id: string, world: boolean): Update?
	local spec = grades[id]
	if not spec then
		return nil
	end
	local n, center = spec.level, spec.core
	local hue = Color3.fromHex(spec.color)
	local hot = hue:Lerp(Color3.new(1, 1, 1), 0.76)
	local fx = Instance.new("Folder")
	fx.Name = "CrateAura"
	fx.Parent = parent
	local function make(name: string, color: Color3): Part
		local p = Instance.new("Part")
		p.Name = name
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.Material = Enum.Material.Neon
		p.Color = color
		p.Parent = fx
		return p
	end
	local glow = make("Halo", hue)
	glow.Shape = Enum.PartType.Ball
	local glint = make("Glint", hot)
	local pool = make("Landing", hue)
	pool.Shape = Enum.PartType.Cylinder
	local light: PointLight? = nil
	if world then
		local lamp = Instance.new("PointLight")
		lamp.Range = 5 + n * 1.8
		lamp.Color = hue
		lamp.Parent = glint
		light = lamp
	end
	local sparks: { Part } = {}
	local tails: { Part } = {}
	for i = 1, n * 3 do
		sparks[i] = make("Shard", if i % 3 == 0 then hot else hue)
		if n >= 2 then
			tails[i] = make("Trail", hue)
		end
	end
	local ribbons: { Part } = {}
	if n >= 3 then
		for _ = 1, (if n == 4 then 12 else 4) do
			table.insert(ribbons, make("Outline", hue:Lerp(Color3.new(0, 0, 0), 0.83)))
			table.insert(ribbons, make("Current", hue))
			table.insert(ribbons, make("Filament", hot))
		end
	end
	return function(root: CFrame, t: number, land: number, open: number, lid: CFrame?)
		local pulse = 0.5 + 0.5 * math.sin(t * (1.6 + 0.55 * n))
		local fade = if n == 4 then open * 0.75 else math.min(1, open * 4)
		local power = (0.65 + 0.35 * pulse) * (1 - fade)
		local d = 1 + n * 0.47 + pulse * 0.5
		glow.Size = V(d, d, 0.55)
		glow.CFrame = root * CFrame.new(center)
		glow.Transparency = 1 - power * 0.32
		glint.Size = V(d * (0.8 + 0.25 * n), 0.065 + 0.02 * n, 0.09)
		glint.CFrame = root * CFrame.new(center + V(0, 0, 0.2))
		glint.Transparency = 1 - power
		pool.Size = V(0.055, 8 + 2 * land, 10 + 2 * land)
		pool.CFrame = root * CFrame.new(0, 0.08, 0) * CFrame.Angles(0, 0, math.pi / 2)
		pool.Transparency = 1 - land * power * (0.23 + 0.07 * n)
		if light then
			light.Brightness = power * (0.4 + n * 0.45 + land)
		end
		for i, p in sparks do
			local f = (i * 0.618 + t * (0.26 + n * 0.06 + i % 3 * 0.043)) % 1
			local side = if i % 2 == 0 then 1 else -1
			local x = side * (2.4 + (i * 1.37) % 3.1 + f * 0.8)
			local y = 2 + f * (4 + n * 1.15) + open * f * 2
			local z = center.Z + 0.6 - 0.32 * (i % 3)
			local size = 0.08 + n * 0.04
			local a = math.sin(math.pi * f) * (1 - open)
			p.Size = V(size, size, 0.08)
			p.CFrame = root * CFrame.new(x, y, z) * CFrame.Angles(0, 0, 0.785 + t * 0.8)
			p.Transparency = 1 - a
			local tail = tails[i]
			if tail then
				tail.Size = V(0.055, n * 0.22 * a + 0.03, 0.055)
				tail.CFrame = root
					* CFrame.new(x - side * 0.04, y - tail.Size.Y / 2, z)
					* CFrame.Angles(0, 0, -side * 0.1)
				tail.Transparency = 1 - a * 0.58
			end
		end
		-- Mint chevrons climb from the seal. Two jagged arcs run from the Kingpin's gold corners to its knuckles.
		local anchor = if n == 4 and lid then lid else root
		local k = 0
		for _, side in { -1, 1 } do
			local last = if n == 4 then V(side * 5.3, 7.45, 4.5) else center + V(side * 1.7, 0, 0.06)
			for j = 1, (if n == 4 then 6 elseif n == 3 then 2 else 0) do
				local point
				if n == 4 then
					-- No two corners alike: with even teeth and one thickness it looked like a drawn line.
					local step = math.floor(t * 9)
					local jitter, sway =
						math.sin(j * 13 + side * 4 + step * 1.77), math.sin(j * 7.3 + side + step * 2.9)
					point = if j == 6
						then V(0, 10.1, 4.5)
						else V(side * (5.3 - j * 0.88 + 0.25 * sway), 7.7 + j * 0.4 + 0.6 * jitter, 4.5)
				else
					point = center + V(side * (1.7 + j * 1.66), (j % 2) * (0.55 + pulse * 0.35), 0.06)
				end
				local line = anchor * CFrame.lookAt((last + point) * 0.5, point)
				for layer, full in { 0.38, 0.24, 0.085 } do
					k += 1
					-- The Kingpin's arcs get thinner toward the middle.
					local width = full * (if n == 4 then 1.15 - j * 0.14 else 1)
					local p = ribbons[k]
					p.Size = V(0.055, width, (last - point).Magnitude + width * 0.35)
					p.CFrame = line + anchor.ZVector * (layer * 0.065)
					p.Transparency = 1
						- power
							* (if layer == 1
								then (if n == 4 then 0.3 else 0.68)
								elseif layer == 2 and n == 4 then 0.6
								else 1)
				end
				last = point
			end
		end
	end
end

function Aura.preview(view: ViewportFrame, id: string)
	local update = Aura.build(view, id, false)
	if not update then
		return
	end
	local gui = game:GetService("GuiService")
	local elapsed = 0
	update(CFrame.identity, 0, 0.5, 0)
	local connection = game:GetService("RunService").PreRender:Connect(function(dt)
		elapsed += dt
		if elapsed < 1 / 24 or gui.ReducedMotionEnabled then
			return
		end
		elapsed = 0
		local node: Instance? = view
		while node do
			if (node:IsA("GuiObject") and not node.Visible) or (node:IsA("ScreenGui") and not node.Enabled) then
				return
			end
			node = node.Parent
		end
		update(CFrame.identity, os.clock(), 0.5, 0)
	end)
	view:WaitForChild("CrateAura").Destroying:Once(function()
		connection:Disconnect()
	end)
end
return Aura

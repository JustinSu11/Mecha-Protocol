--!nocheck
-- Turns the hangar ring from clean sci-fi blue to grimdark: Justin's direction is the weight of Warhammer and the
-- exposed machinery of Armored Core, which keeps to muted grey and rust with warning stripes as the accent
-- (docs/maps/hangar.md). Version 79 read as teal metal with white and cyan neon.
--
-- - Big CorrodedMetal parts become Metal. Stretched over 60 to 150 studs, CorrodedMetal's pattern reads as pink
--   stone. Small props keep it.
-- - Every color loses most of its saturation and some brightness, and blues turn to gunmetal. Hazard yellow and
--   red stay bright, as the only accents.
-- - White and cyan neon and lights turn to the amber of sodium work lamps.
-- The numbers are Claude's choice, for Danny's agent to judge (D124). Run it once in Studio:
-- `require(palette)(workspace.SoloYard.HangarRing)`, and on `workspace.SoloYard.Practice`, the test track behind the
-- dock gates. Version 90 of the shared place is the one before it. Neon at full amber renders lemon yellow, so the
-- strips use a darker orange.

local AMBER = Color3.fromRGB(190, 88, 24)
local LAMP = Color3.fromRGB(255, 196, 140)

local function accent(h, s)
	-- Hazard yellow and orange (hue 30-60) and red (0-12 or 345-360), when they are strong.
	return s > 0.55 and (h <= 12 / 360 or h >= 345 / 360 or (h >= 30 / 360 and h <= 60 / 360))
end

local function cold(c)
	local h, s, v = c:ToHSV()
	return s < 0.25 and v > 0.7 or (h >= 160 / 360 and h <= 240 / 360)
end

local function mute(c)
	local h, s, v = c:ToHSV()
	if accent(h, s) then
		return Color3.fromHSV(h, s * 0.85, v * 0.8)
	end
	if h >= 160 / 360 and h <= 250 / 360 then
		return Color3.fromHSV(h, s * 0.2, math.min(v * 0.7, 0.36))
	end
	return Color3.fromHSV(h, s * 0.45, math.min(v * 0.75, 0.42))
end

return function(root)
	local parts, neon, lights = 0, 0, 0
	for i, d in root:GetDescendants() do
		if d:IsA("BasePart") then
			if d.Material == Enum.Material.Neon then
				if cold(d.Color) then
					d.Color = AMBER
					neon += 1
				end
			else
				d.Color = mute(d.Color)
				if d.Material == Enum.Material.CorrodedMetal and math.max(d.Size.X, d.Size.Y, d.Size.Z) > 30 then
					d.Material = Enum.Material.Metal
				end
				parts += 1
			end
		elseif (d:IsA("TextLabel") or d:IsA("TextButton")) and cold(d.TextColor3) then
			-- Sign text on SurfaceGuis: the same sodium amber as the strips, but brighter, since text doesn't glow.
			d.TextColor3 = LAMP
		elseif d:IsA("Light") and cold(d.Color) then
			d.Color = LAMP
			lights += 1
		end
		if i % 2000 == 0 then
			task.wait()
		end
	end
	return `{parts} parts muted, {neon} neon and {lights} lights turned amber`
end

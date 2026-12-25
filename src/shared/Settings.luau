--!strict
-- The settings a player can change. The save keeps them, and PlayerSettings on their device applies them.

local Settings = {}

-- "Toggle" is off as 0 and on as 1. A "Percent" goes from `least` to `most` in steps of `step`.
export type Kind = "Percent" | "Toggle"
export type Setting = {
	id: string,
	name: string,
	kind: Kind,
	default: number,
	least: number,
	most: number,
	step: number,
}
-- Only what the player changed has to be in it.
export type Values = { [string]: number }

-- With fewer flashes, a flash is this much as strong. It stays, so nobody misses that they were hit.
local SOFTER = 0.4

local function percent(id: string, name: string, least: number, most: number): Setting
	return { id = id, name = name, kind = "Percent", default = 100, least = least, most = most, step = 10 }
end

-- In the order a screen lists them. There is no music yet, so it has no volume.
Settings.list = {
	-- Guns, hits, steps and everything else that happens in the game, as against the sounds of the screens.
	percent("GameVolume", "Game sounds", 0, 100),
	percent("MenuVolume", "Menu sounds", 0, 100),
	percent("LookSpeed", "Look speed", 20, 200),
	{ id = "FewerFlashes", name = "Fewer flashes", kind = "Toggle", default = 0, least = 0, most = 1, step = 1 },
} :: { Setting }

Settings.byId = {} :: { [string]: Setting }
for _, setting in Settings.list do
	Settings.byId[setting.id] = setting
end

-- Reads settings that were sent or stored, without trusting them. Anything unknown or out of range is left out.
function Settings.read(raw: unknown): Values
	local values: Values = {}
	if type(raw) ~= "table" then
		return values
	end
	local data = raw :: { [string]: unknown }
	for _, setting in Settings.list do
		local value = data[setting.id]
		if
			type(value) == "number"
			and value >= setting.least
			and value <= setting.most
			and value % setting.step == 0
		then
			values[setting.id] = value
		end
	end
	return values
end

function Settings.get(values: Values, id: string): number
	return values[id] or Settings.byId[id].default
end

-- The value one step down or up, with `direction` -1 or 1. It stops at both ends.
function Settings.step(id: string, value: number, direction: number): number
	local setting = Settings.byId[id]
	return math.clamp(value + direction * setting.step, setting.least, setting.most)
end

-- The value as a screen shows it, such as "80%" or "Off".
function Settings.text(id: string, value: number): string
	if Settings.byId[id].kind == "Toggle" then
		return if value == 1 then "On" else "Off"
	end
	return `{value}%`
end

-- How strong a flash of `strength` shows.
function Settings.flash(strength: number, hasFewer: boolean): number
	return if hasFewer then strength * SOFTER else strength
end

return Settings

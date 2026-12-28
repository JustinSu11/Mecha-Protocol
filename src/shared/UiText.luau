--!strict
-- Small pieces of text every screen writes the same way.
local UiText = {}

-- 12400 becomes "12,400". Whole numbers only: anything after the point is dropped.
function UiText.number(value: number): string
	local digits = string.format("%d", math.abs(value) // 1)
	local grouped = string.reverse((string.gsub(string.reverse(digits), "(%d%d%d)", "%1,")))
	grouped = string.gsub(grouped, "^,", "")
	return if value <= -1 then "-" .. grouped else grouped
end

-- A number of a mech: 48.5, but 1,044 from a thousand up, where the rest says nothing.
function UiText.stat(value: number): string
	local short = math.round(value * 10) / 10
	return if math.abs(short) < 1000 then string.format("%g", short) else UiText.number(math.round(value))
end

-- Time left as 1:05, or 2:01:05 from an hour up. Never below zero.
function UiText.clock(seconds: number): string
	local left = math.max(0, math.ceil(seconds))
	if left >= 3600 then
		return string.format("%d:%02d:%02d", left // 3600, left // 60 % 60, left % 60)
	end
	return string.format("%d:%02d", left // 60, left % 60)
end

-- A long wait as "3d 4h", and from the last day on as a clock.
function UiText.days(seconds: number): string
	local hours = math.max(0, seconds) // 3600
	return if hours >= 24 then string.format("%dd %dh", hours // 24, hours % 24) else UiText.clock(seconds)
end

local ESCAPES = { ["&"] = "&amp;", ["<"] = "&lt;", [">"] = "&gt;", ['"'] = "&quot;", ["'"] = "&apos;" }

-- Makes text a player wrote safe to show in a label that reads tags, such as a name with a < in it.
function UiText.escape(text: string): string
	return (string.gsub(text, "[&<>\"']", ESCAPES))
end

-- Wraps text in a color tag for a label that reads tags. `hex` is six digits, as in Grades.colors.
function UiText.colored(text: string, hex: string): string
	return `<font color="#{hex}">{text}</font>`
end

-- The letter that stands for a name in a picture's place. A letter can be several bytes, as in a Chinese display name.
function UiText.initial(name: string): string
	return string.upper(string.match(name, utf8.charpattern) or "")
end

-- How much of a goal is done, from 0 to 1, for a bar. A goal of nothing counts as done.
function UiText.share(done: number, goal: number): number
	if goal <= 0 then
		return 1
	end
	return math.clamp(done / goal, 0, 1)
end

return UiText

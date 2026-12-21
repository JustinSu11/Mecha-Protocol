--!strict
-- The words over a pilot's head: title, then [CLAN] and the player's name, then the clone number on its own small line.
local PilotTagText = {}

-- Players choose their name and their clan's tag, so both are escaped before they go into rich text.
local function safe(text: string): string
	return (string.gsub(string.gsub(string.gsub(text, "&", "&amp;"), "<", "&lt;"), ">", "&gt;"))
end

-- The clone number never stands in for the name. It is nil until the player's save has loaded.
function PilotTagText.write(name: string, clone: number?, title: string?, clan: string?): string
	local lines = {}
	if title then
		table.insert(lines, `<font color="#F0BE28">{title}</font>`)
	end
	local tag = if clan then `<font color="#7FE0FF">[{safe(clan)}]</font> ` else ""
	table.insert(lines, tag .. safe(name))
	if clone then
		table.insert(lines, `<font size="12" color="#C8CDD4">Clone #{clone}</font>`)
	end
	return table.concat(lines, "\n")
end

return PilotTagText

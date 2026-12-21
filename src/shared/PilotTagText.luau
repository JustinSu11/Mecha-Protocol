--!strict
-- The words over a pilot's head: title, then [CLAN] and the player's name, then the clone number on its own small line.
-- While they look for a squad, that line also says how good they are.
local PilotTagText = {}

-- Players choose their name and their clan's tag, so both are escaped before they go into rich text.
local function safe(text: string): string
	return (string.gsub(string.gsub(string.gsub(text, "&", "&amp;"), "<", "&lt;"), ">", "&gt;"))
end

-- The clone number never stands in for the name. It is nil until the player's save has loaded.
function PilotTagText.write(name: string, clone: number?, title: string?, clan: string?, about: string?): string
	local lines = {}
	if title then
		table.insert(lines, `<font color="#F0BE28">{title}</font>`)
	end
	local tag = if clan then `<font color="#7FE0FF">[{safe(clan)}]</font> ` else ""
	table.insert(lines, tag .. safe(name))
	if clone then
		local more = if about then ` · {about}` else ""
		table.insert(lines, `<font size="12" color="#C8CDD4">Clone #{clone}{more}</font>`)
	end
	return table.concat(lines, "\n")
end

return PilotTagText

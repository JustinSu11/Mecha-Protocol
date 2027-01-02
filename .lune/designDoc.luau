-- The whole design doc as one text, in the order of its index, for the tests that compare the game with it.
local fs = require("@lune/fs")

local DesignDoc = {}

-- The pages in the list of the index, which has each one as a heading.
function DesignDoc.pages(): { string }
	local pages: { string }, seen: { [string]: boolean } = {}, {}
	for name in string.gmatch(fs.readFile("docs/DESIGN.md"), "\n### %[[^%]]+%]%(design/([%w%-]+%.md)%)") do
		if not seen[name] then
			seen[name] = true
			table.insert(pages, name)
		end
	end
	return pages
end

function DesignDoc.read(): string
	local texts = {}
	for _, name in DesignDoc.pages() do
		table.insert(texts, (string.gsub(fs.readFile(`docs/design/{name}`), "\r", "")))
	end
	return table.concat(texts, "\n")
end

return DesignDoc

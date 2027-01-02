-- Finds links between our pages that lead nowhere: to a page that is gone, or to a section that was renamed or moved.
local DocLinks = {}

export type Broken = { page: string, line: number, link: string }

-- Calls `each` with every line of a page that isn't in a code block.
local function eachLine(text: string, each: (line: string, number: number) -> ())
	local isCode = false
	for number, raw in string.split(text, "\n") do
		local line = string.gsub(raw, "\r$", "")
		if string.match(line, "^%s*```") then
			isCode = not isCode
		elseif not isCode then
			each(line, number)
		end
	end
end

-- The name that GitHub gives a heading in a link.
function DocLinks.slug(heading: string): string
	local text = string.gsub(heading, "%[([^%]]*)%]%([^%)]*%)", "%1")
	text = string.gsub(string.lower(text), "[^%w%s_\128-\255%-]", "")
	return (string.gsub(text, "%s", "-"))
end

-- Every section of a page that a link can lead to.
function DocLinks.anchors(text: string): { [string]: boolean }
	local anchors: { [string]: boolean }, count: { [string]: number } = {}, {}
	eachLine(text, function(line)
		local heading = string.match(line, "^#+%s+(.-)%s*$")
		if heading then
			local slug = DocLinks.slug(heading)
			local before = count[slug] or 0
			count[slug] = before + 1
			anchors[if before == 0 then slug else `{slug}-{before}`] = true
		end
		for id in string.gmatch(line, '<a id="([^"]+)">') do
			anchors[id] = true
		end
	end)
	return anchors
end

-- "docs/design/../models/README.md" becomes "docs/models/README.md".
function DocLinks.resolve(page: string, target: string): string
	local parts = string.split(page, "/")
	table.remove(parts)
	for _, part in string.split(target, "/") do
		if part == ".." then
			table.remove(parts)
		elseif part ~= "." then
			table.insert(parts, part)
		end
	end
	return table.concat(parts, "/")
end

-- `pages` has the text of every page by its path. Only links to a section or to another page count, not pictures or sites.
function DocLinks.broken(pages: { [string]: string }): { Broken }
	local anchors: { [string]: { [string]: boolean } } = {}
	for path, text in pages do
		anchors[path] = DocLinks.anchors(text)
	end
	local broken: { Broken } = {}
	for path, text in pages do
		eachLine(text, function(line, number)
			for link in string.gmatch((string.gsub(line, "`[^`]*`", "")), "%]%(([^%)%s]+)%)") do
				local target, section = string.match(link, "^([^#]*)#?(.*)$")
				if string.find(link, ":", 1, true) or not (target == "" or string.match(target :: string, "%.md$")) then
					continue
				end
				local found = anchors[if target == "" then path else DocLinks.resolve(path, target :: string)]
				if not found or (section ~= "" and not found[section :: string]) then
					table.insert(broken, { page = path, line = number, link = link })
				end
			end
		end)
	end
	table.sort(broken, function(a, b)
		return if a.page == b.page then a.line < b.line else a.page < b.page
	end)
	return broken
end

return DocLinks

--!strict
-- The number on a sign of a copied map piece, such as "AIRLOCK   /   07".
local SignText = {}

-- `value` is a number, or a name that ends in two digits such as "Bay11". Returns nothing for anything else.
function SignText.number(value: unknown): string?
	if type(value) == "number" then
		return string.format("%02d", value)
	elseif type(value) == "string" then
		return string.match(value, "%d%d$")
	end
	return nil
end

-- Words with spaces between their letters, such as "E X I T", get a wider gap too.
function SignText.add(text: string, number: string): string
	local isSpaced = string.match(text, "^%S %S") ~= nil
	local gap = string.rep(" ", if isSpaced then 4 else 3)
	return `{text}{gap}/{gap}{number}`
end

return SignText

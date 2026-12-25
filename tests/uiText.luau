--!strict
local UiText = require("../src/shared/UiText")

assert(UiText.number(0) == "0")
assert(UiText.number(999) == "999")
assert(UiText.number(1000) == "1,000")
assert(UiText.number(12400) == "12,400")
assert(UiText.number(123456) == "123,456", "Six digits got a comma in front")
assert(UiText.number(1234567) == "1,234,567")
assert(UiText.number(-2500) == "-2,500")
assert(UiText.number(1600.9) == "1,600", "Scrap is counted whole")

-- On 2026-12-25 a firepower of 1044.4 ran into its name in build mode.
assert(UiText.stat(1044.4) == "1,044" and UiText.stat(12840.5) == "12,841")
assert(UiText.stat(48.5) == "48.5" and UiText.stat(240) == "240" and UiText.stat(0) == "0")
assert(UiText.stat(999.96) == "1,000", "Rounding up to a thousand lost the comma")

assert(UiText.clock(0) == "0:00")
assert(UiText.clock(65) == "1:05")
assert(UiText.clock(59.2) == "1:00", "A started second counts, like the match timer")
assert(UiText.clock(3599) == "59:59")
assert(UiText.clock(7265) == "2:01:05")
assert(UiText.clock(-3) == "0:00")
assert(UiText.days(3 * 86400 + 4 * 3600 + 59) == "3d 4h", "Long waits count days and hours")
assert(UiText.days(86400) == "1d 0h")
assert(UiText.days(7265) == "2:01:05", "The last day counts down like a clock")

-- A player name or build name must never be read as a tag.
assert(UiText.escape("<b>Tom & 'Jerry'</b>") == "&lt;b&gt;Tom &amp; &apos;Jerry&apos;&lt;/b&gt;")
assert(UiText.escape('say "hi"') == "say &quot;hi&quot;")
assert(UiText.escape("Plain name 42") == "Plain name 42")
assert(UiText.colored("Forbidden", "FF3B3B") == '<font color="#FF3B3B">Forbidden</font>')

assert(UiText.share(3, 10) == 0.3)
assert(UiText.share(12, 10) == 1, "A bar never goes past full")
assert(UiText.share(-1, 10) == 0)
assert(UiText.share(0, 0) == 1, "Nothing to do is done")
print("ok: numbers with commas, clocks, safe names and bar shares")

-- A display name can start with a letter of several bytes. Half of one shows as a broken character.
assert(UiText.initial("danny") == "D" and UiText.initial("Vex") == "V")
assert(UiText.initial("修理工") == "修" and UiText.initial("Émile") == "É" and UiText.initial("") == "")

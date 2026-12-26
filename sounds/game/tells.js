// Four numbers for a hit or a gun: how sharp it starts, how much it rings, whether it comes back like a second hit,
// and whether a gun bangs twice.
// CRITIC.md says what they mean and where the limits come from. Nothing is saved or sent.
//
// 1. Start `python -m http.server` in the folder with your sounds and open that page.
// 2. Paste this whole file into the console of that page.
// 3. await tells("Hit-g-1.ogg")
window.tells = async (file) => {
	const rate = 48000
	const data = await (await fetch(file)).arrayBuffer()
	const sound = await new OfflineAudioContext(1, 1, rate).decodeAudioData(data)
	const sides = Array.from({ length: sound.numberOfChannels }, (_, i) => sound.getChannelData(i))
	const wave = sides[0].map((_, i) => sides.reduce((sum, side) => sum + side[i], 0) / sides.length)

	// How strong each frequency is in `size` samples from `from`.
	const powers = (from, size, soft) => {
		const real = new Float64Array(size)
		const imaginary = new Float64Array(size)
		for (let i = 0; i < size; i++) {
			const window = soft ? 0.5 - 0.5 * Math.cos((2 * Math.PI * i) / (size - 1)) : 1
			real[i] = (wave[from + i] ?? 0) * window
		}
		for (let i = 1, j = 0; i < size; i++) {
			let bit = size >> 1
			for (; j & bit; bit >>= 1) j ^= bit
			j ^= bit
			if (i < j) [real[i], real[j]] = [real[j], real[i]]
		}
		for (let length = 2; length <= size; length *= 2) {
			for (let k = 0; k < length / 2; k++) {
				const cos = Math.cos((-2 * Math.PI * k) / length)
				const sin = Math.sin((-2 * Math.PI * k) / length)
				for (let a = k; a < size; a += length) {
					const b = a + length / 2
					const x = real[b] * cos - imaginary[b] * sin
					const y = real[b] * sin + imaginary[b] * cos
					real[b] = real[a] - x
					imaginary[b] = imaginary[a] - y
					real[a] += x
					imaginary[a] += y
				}
			}
		}
		return Array.from({ length: size / 2 }, (_, i) => real[i] ** 2 + imaginary[i] ** 2)
	}
	const total = (list) => list.reduce((sum, value) => sum + value, 0)
	const percent = (part, whole) => Math.round((100 * part) / whole)

	// The start: the first 2,048 samples (0.04 s) from where the sound begins.
	const peak = wave.reduce((most, value) => Math.max(most, Math.abs(value)), 0)
	const start = powers(wave.findIndex((value) => Math.abs(value) > 0.05 * peak), 2048, false)
	const above = (hertz) => percent(total(start.slice(Math.round((hertz * 2048) / rate))), total(start))

	// The ring: 0.15 to 0.95 s after the loudest sample, 150 to 6,000 Hz, what stands out as thin steady lines.
	const loudest = wave.findIndex((value) => Math.abs(value) === peak)
	const size = 8192
	const ringing = new Float64Array(size / 2)
	let frames = 0
	const end = Math.min(wave.length, loudest + 0.95 * rate)
	for (let from = loudest + 0.15 * rate; from + size <= end; from += size / 2) {
		const now = powers(from, size, true)
		const all = total(now)
		if (all === 0) continue
		now.forEach((value, i) => (ringing[i] += value / all))
		frames++
	}
	const part = Array.from(ringing.slice(Math.ceil((150 * size) / rate), Math.floor((6000 * size) / rate)))
	const lines = part.filter((value, i) => {
		const near = part.slice(Math.max(0, i - 20), i + 21).sort((a, b) => a - b)
		return value > 6 * near[near.length >> 1]
	})
	const rings = frames ? `${percent(total(lines), total(part))}% of its ring is thin steady lines` : "too short to ring"

	// The second hit: how far it gets louder again while it is still within 10 dB of its loudest.
	// Each level covers 0.1 s, one every 0.025 s.
	const levels = []
	for (let from = 0; from === 0 || from + 4800 < wave.length; from += 1200) {
		levels.push(10 * Math.log10(total(Array.from(wave.slice(from, from + 4800), (value) => value ** 2)) / 4800 + 1e-9))
	}
	const top = Math.max(...levels)
	let lowest = Infinity
	let back = 0
	let when = 0
	for (let i = levels.indexOf(Math.max(...levels.slice(0, 10))); i < levels.length; i++) {
		lowest = Math.min(lowest, levels[i])
		if (levels[i] < top - 10 || levels[i] - lowest <= back) continue
		back = levels[i] - lowest
		when = (i * 1200) / rate
	}
	const second = `it comes back by ${back.toFixed(1)} dB${back >= 1 ? ` at ${when.toFixed(2)} s` : ""}`

	// The double bang: the same within the first 0.35 s, for two shots so close that the levels above melt them into one.
	// Each level covers 0.02 s, one every 0.005 s. The first bang is over once it has dropped by 3 dB.
	const quick = []
	for (let from = 0; from + 960 < wave.length; from += 240) {
		quick.push(10 * Math.log10(total(Array.from(wave.slice(from, from + 960), (value) => value ** 2)) / 960 + 1e-9))
	}
	const loud = Math.max(...quick)
	const first = quick.slice(quick.findIndex((level) => level > loud - 20)).slice(0, 70)
	let high = -Infinity
	let low = Infinity
	let again = 0
	let at = 0
	first.forEach((level, i) => {
		if (low > high - 3 && level > high) high = low = level
		low = Math.min(low, level)
		if (level < loud - 10 || level - low <= again) return
		again = level - low
		at = i * 0.005
	})
	const twice = `a gun bangs again by ${again.toFixed(1)} dB${again >= 1 ? ` at ${at.toFixed(2)} s` : ""}`
	return `${file}: ${above(1000)}% of the start is above 1000 Hz, ${above(3000)}% above 3000 Hz, ${rings}, ${second}, ${twice}`
}

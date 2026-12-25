// Turns a sound in the browser into numbers, so that a reference and our own sound can be compared line by line.
// It plays the sound silently and reads it. It never saves or downloads audio.
//
// 1. Open a page with the sound: a video (YouTube too), or our own file through `python -m http.server` in this folder.
// 2. Paste this whole file into the console of that page.
// 3. await measure(12, 8)   plays 8 seconds from second 12 and answers in text. It takes that long.
//
// First come all sounds it found: when each starts, how loud it is next to the loudest, how long until it is 20 dB down.
// Then the loudest one, slice by slice from its start: level, share of the energy in % for 30-200 / 200-800 /
// 800-3150 / over 3150 Hz, and its three strongest pitches. `await measure(12, 8, 3)` shows the third sound instead.
// The last line has the same for the whole sound until it is 20 dB down, and how far what lies above 6000 Hz is below
// it. That line is the one to compare. A slice of 0.05 s says little: one shot measured twice had 10% and then 40%
// below 200 Hz in its first slice.
window.measure = async (start = 0, seconds = 5, which = 0) => {
	const edges = [30, 200, 800, 3150, 16000]
	const slices = [0, 0.05, 0.15, 0.3, 0.6, 1, 1.5, 2.5, 4]
	const media = document.querySelector("#movie_player video, video, audio")
	if (!media) return "No sound on this page"
	if (document.querySelector("#movie_player.ad-showing")) return "An ad is playing: wait or skip it, then measure again"
	if (!window.measureTap) {
		const context = new AudioContext()
		const tap = context.createAnalyser()
		tap.fftSize = 2048
		tap.smoothingTimeConstant = 0
		tap.minDecibels = -120
		context.createMediaElementSource(media).connect(tap)
		window.measureTap = { context, tap }
	}
	const { context, tap } = window.measureTap
	await context.resume()
	const sleep = (ms) => new Promise((done) => setTimeout(done, ms))
	media.pause()
	media.muted = false
	media.volume = 1
	media.currentTime = start
	await sleep(300)
	await media.play()
	const bins = new Float32Array(tap.frequencyBinCount)
	const hz = context.sampleRate / tap.fftSize
	const rows = []
	const limit = performance.now() + seconds * 1000 + 3000
	while (performance.now() < limit && media.currentTime < start + seconds && !media.ended) {
		tap.getFloatFrequencyData(bins)
		const power = Array.from(bins, (level, bin) => (bin * hz < 30 ? 0 : 10 ** (level / 10)))
		rows.push({ at: media.currentTime, power, all: power.reduce((sum, value) => sum + value, 0) })
		await sleep(10)
	}
	media.pause()
	const top = Math.max(...rows.map((row) => row.all))
	if (!(top > 1e-9)) return "Silent: a muted tab, or a page that doesn't let its sound be read"
	const level = (row) => 10 * Math.log10(row.all / top + 1e-9)
	// Noise flickers, so a start is looked for in the average of 40 ms.
	for (const row of rows) {
		const near = rows.filter((other) => other.at > row.at - 0.04 && other.at <= row.at)
		row.smooth = level({ all: near.reduce((sum, other) => sum + other.all, 0) / near.length })
	}

	// A new sound is at least 6 dB louder than 80 ms before.
	const sounds = []
	rows.forEach((row, index) => {
		const before = rows.findLast((other, at) => at < index && other.at <= row.at - 0.08)
		const last = sounds.at(-1)
		const rises = !before || row.smooth - before.smooth > 6
		if (row.smooth > -24 && rises && !(last && row.at - last.from < 0.12)) {
			sounds.push({ from: row.at, to: row.at, peak: level(row) })
		}
		const now = sounds.at(-1)
		if (now) {
			now.peak = Math.max(now.peak, level(row))
			if (level(row) > now.peak - 20) now.to = row.at
		}
	})
	const share = (power) => {
		const parts = edges.slice(1).map((to, index) => power.reduce(
			(sum, value, bin) => sum + (bin * hz >= edges[index] && bin * hz < to ? value : 0), 0))
		const sum = parts.reduce((a, b) => a + b, 0) || 1
		return parts.map((part) => Math.round((100 * part) / sum)).join("/")
	}
	const pitches = (power) => {
		const peaks = [...power.keys()].filter((bin) => power[bin] > (power[bin - 1] ?? 0) && power[bin] >= (power[bin + 1] ?? 0))
		return peaks.sort((a, b) => power[b] - power[a]).slice(0, 3).map((bin) => Math.round(bin * hz)).join(", ")
	}
	const mean = (part) => part[0].power.map((_, bin) => part.reduce((sum, row) => sum + row.power[bin], 0) / part.length)
	const lines = sounds.slice(0, 30).map((sound, index) =>
		`${index + 1}. at ${sound.from.toFixed(2)} s, ${sound.peak.toFixed(0)} dB, ${(sound.to - sound.from).toFixed(2)} s`)
	const chosen = sounds[which - 1] ?? sounds.reduce((a, b) => (b.peak > a.peak ? b : a))
	const next = sounds[sounds.indexOf(chosen) + 1]
	lines.push(`Sound ${sounds.indexOf(chosen) + 1}, from its start:`)
	slices.slice(1).forEach((to, index) => {
		const part = rows.filter((row) => row.at >= chosen.from + slices[index] && row.at < chosen.from + to && !(next && row.at >= next.from))
		if (!part.length) return
		const power = mean(part)
		const loud = level({ all: power.reduce((sum, value) => sum + value, 0) })
		lines.push(`${slices[index]}-${to} s: ${loud.toFixed(0)} dB, ${share(power)}, ${pitches(power)} Hz`)
	})
	const whole = mean(rows.filter((row) => row.at >= chosen.from && row.at <= chosen.to))
	const energy = (from) => whole.reduce((sum, value, bin) => sum + (bin * hz >= from && bin * hz < 16000 ? value : 0), 0)
	const treble = 10 * Math.log10(energy(6000) / energy(30) + 1e-12)
	const length = (chosen.to - chosen.from).toFixed(2)
	lines.push(`Whole, 20 dB down after ${length} s: ${share(whole)}, above 6000 Hz ${treble.toFixed(0)} dB, ${pitches(whole)} Hz`)
	return lines.join("\n")
}

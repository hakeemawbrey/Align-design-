// Film 2 score + sound cues (teaser-sound format). Scene agents ADD their cues to CUES via their own arrays below.
// kinds: tick (t, gain) · whoosh (t, len, gain) · bell (t, hz, gain, decay, pan) · boom (t, gain) · glitter (t0, t1) · riser (t0, t1, gain)
import { DURATION, F8_OFF } from './scenes/index.js'
import { shiftCues } from './scenes/shift.js'
import { cues as c1 } from './scenes/f1-old.js'
import { cues as c2 } from './scenes/f2-flip.js'
import { cues as c3 } from './scenes/f3-chart.js'
import { cues as c4 } from './scenes/f4-chance.js'
import { cues as c5 } from './scenes/f5-stars.js'
import { cues as c6 } from './scenes/f6-reveal.js'
import { cues as c7 } from './scenes/f7-talk.js'
import { cues as c8 } from './scenes/f8-end.js'
// the promo end card (s8) at 30.55: rings, chakra chimes bottom→top, wordmark, sub-line, Join now
const END_CUES = [
  ['whoosh', 30.5, 0.6, 0.07],
  ...[293.66, 369.99, 440, 554.37, 587.33, 739.99, 880].map((f, i) => ['bell', 31.0 + i * 0.07, f, 0.06, 2.2, (i - 3) * 0.12]),
  ['boom', 31.45, 0.22], ['bell', 31.47, 146.83, 0.05, 3.2, 0],
  ['bell', 31.8, 587.33, 0.03, 2.4, 0],
  ['bell', 32.15, 880, 0.035, 1.8, 0.1], ['glitter', 32.15, 32.6],
  ...[293.66, 369.99, 440, 587.33, 739.99, 880, 1174.66].map((f, i) => ['bell', 32.15 + i * 0.06, f, 0.018, 1.6, (i - 3) * 0.1]),
]
export default {
  id: 'film2', duration: DURATION,
  music: {
    // cold, sparse minor pulse for the old way → warm Align D-major world after the flip
    chords: [
      [0, 4.1, [110, 164.81, 220, 261.63]],           // Am (cold)
      [4.1, 10.5, [146.83, 220, 329.63, 369.99, 554.37]], // Dmaj9 — the flip, colour floods in
      [10.5, 15, [123.47, 185, 293.66, 329.63, 440]],    // Bm9
      [15, 20, [98, 196, 293.66, 369.99, 493.88]],       // Gmaj7
      [20, 24, [110, 220, 277.18, 329.63, 493.88]],      // A add9
      [24, 29.2, [123.47, 185, 293.66, 369.99, 440]],     // Bm9 — mutual, the talk deck
      [29.2, 35, [146.83, 220, 293.66, 369.99, 440, 659.25]], // D resolve — the line and the Houston beta card
    ],
    bpm: 96, beatFrom: 4.4, beatTo: 30.4,
  },
  cues: [...(c1 || []), ...(c2 || []), ...(c3 || []), ...(c4 || []), ...(c5 || []), ...(c6 || []), ...(c7 || []), ...shiftCues(c8, F8_OFF), ...END_CUES],
}

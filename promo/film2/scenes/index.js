// Film 2 scene order (z-order follows this list). Beat map lives in ../BRIEF.md (v4) and ../V5.md (v5).
// v5 ("Flip it" in the finalized promo style): f1–f6 as before on the promo's violet sky with holo cards,
// f7 = the promo's two-card "You both aligned." + talk-deck fan, f8's "Take a chance on the stars." shifted to
// 29.2, then the promo's end card (s8) with HOUSTON BETA · JAN 9TH and a Join now pill.
import f1 from './f1-old.js'
import f2 from './f2-flip.js'
import f3 from './f3-chart.js'
import f4 from './f4-chance.js'
import f5 from './f5-stars.js'
import f6 from './f6-reveal.js'
import f7 from './f7-talk.js'
import f8 from './f8-end.js'
import { sceneEnd } from '../../src/scenes/s8-end.js'
import { VERT } from '../../src/scenes/common.js'
import { shifted } from './shift.js'
export const F8_OFF = 2.6          // f8 authored at 26.6 → plays from 29.2
export const END_OFF = 3.6         // s8 authored at 26.95 → plays from 30.55
export const END_HOLD = 1.4
export const DURATION = 35
const end = (stage) => sceneEnd(stage, { sub: VERT ? 'HOUSTON BETA\nJAN 9TH' : 'HOUSTON BETA  ·  JAN 9TH', subSpacing: '0.3em', cta: 'Join now', moonRow: false, hold: END_HOLD })
export const SCENES = [f1, f2, f3, f4, f5, f6, f7, shifted(f8, F8_OFF), shifted(end, END_OFF, { fadeIn: 0.35 })]

// Run a scene built on another clock at an offset: film time t plays the scene at t - off.
export function shifted(build, off, extra = {}) {
  return async (stage) => {
    const s = await build(stage)
    const o = { ...s, ...extra, start: s.start + off, end: s.end + off, update: t => s.update(t - off) }
    if (s.fx) o.fx = (ctx, t) => s.fx(ctx, t - off)
    if (s.fxStart != null) o.fxStart = s.fxStart + off
    if (s.fxEnd != null) o.fxEnd = s.fxEnd + off
    return o
  }
}
export const shiftCues = (cues, off) => (cues || []).map(([k, t, ...a]) => k === 'glitter' || k === 'riser' ? [k, t + off, a[0] + off, ...a.slice(1)] : [k, t + off, ...a])

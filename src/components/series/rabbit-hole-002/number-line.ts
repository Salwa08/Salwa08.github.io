export function float32Positions(base: number, displacement: number) {
  const rounded = Math.fround(base);
  const endpoint = Math.fround(base + displacement);
  const spacing = 2 ** (Math.floor(Math.log2(rounded)) - 23);
  const span = Math.max(spacing * 4, displacement, endpoint - rounded);
  const step = spacing * Math.max(1, Math.ceil(span / (spacing * 6)));
  const ticks = Array.from({ length: 1 + Math.floor(span / step) }, (_, i) => i * step);
  return { rounded, endpoint, spacing, span, ticks, displacementAfter: endpoint - rounded };
}

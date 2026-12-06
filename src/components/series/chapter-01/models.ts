export const base = 10_000;

export function vocabularyCosts(vocabulary: number, dimension: number, bytes: number, tied: boolean) {
  const embedding = vocabulary * dimension * bytes / 2 ** 20;
  return {
    embedding,
    combined: embedding * (tied ? 1 : 2),
    projection: 2 * dimension * vocabulary / 1e9,
  };
}

export function sinusoidal(position: number, pair: number, dimension = 8) {
  const frequency = base ** (-2 * pair / dimension);
  return { frequency, sin: Math.sin(position * frequency), cos: Math.cos(position * frequency) };
}

export function sinusoidPath(pair: number, key: 'sin' | 'cos', start: number, span: number) {
  const samples = Math.ceil(span * (pair === 0 ? 2 : 0.5));
  return Array.from({ length: samples + 1 }, (_, i) => {
    const progress = i / samples;
    const height = 27 - 22 * sinusoidal(start + span * progress, pair)[key];
    return (i ? 'L' : 'M') + (progress * 256).toFixed(2) + ' ' + height.toFixed(2);
  }).join('');
}

export function visibleKeys(order: number[], joint: boolean) {
  return order.map((query, row) => order.map((key, column) => joint ? key <= query : column <= row));
}

export const geometryFrequency = 0.22;

export function geometry(query: number, key: number, shift: number) {
  const q = geometryFrequency * (query + shift);
  const k = Math.PI / 4 + geometryFrequency * (key + shift);
  return { q, k, dot: Math.cos(Math.PI / 4 + geometryFrequency * (key - query)) };
}

export function geometryTip(angle: number, radius: number) {
  return { x: 90 + radius * Math.cos(angle), y: 90 - radius * Math.sin(angle) };
}

export function geometryArc(query: number, key: number) {
  const radius = 29;
  const start = geometryTip(query, radius);
  const end = geometryTip(key, radius);
  const direction = Math.sin(key - query) < 0 ? 1 : 0;
  return 'M' + start.x + ' ' + start.y + 'A29 29 0 0 ' + direction + ' ' + end.x + ' ' + end.y;
}

export function rotationCounts(step: number) {
  return { recomputed: step * (step + 1) / 2, cached: step };
}

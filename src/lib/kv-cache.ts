// The illustrative decoder in the article uses full attention at every layer.
export const decoder = { layers: 32, queryHeads: 32, headWidth: 128 };
export const budgetBytes = 6 * 2 ** 30;
export const initialCache = { tokens: 4096, batch: 1, kvHeads: 8, scalarBytes: 2 };

export function payloadBytes({ tokens, batch, kvHeads, scalarBytes }: typeof initialCache) {
  return 2 * decoder.layers * batch * tokens * kvHeads * decoder.headWidth * scalarBytes;
}

const number = new Intl.NumberFormat('en', { maximumFractionDigits: 3 });

export function memoryLabel(bytes: number) {
  for (const [unit, scale] of [['GiB', 2 ** 30], ['MiB', 2 ** 20], ['KiB', 2 ** 10]] as const) {
    if (bytes >= scale) return number.format(bytes / scale) + ' ' + unit;
  }
  return bytes.toLocaleString('en') + ' bytes';
}

export function budgetLabel(bytes: number) {
  if (bytes === budgetBytes) return 'Exactly 100% of the 6 GiB budget.';
  const percent = bytes * 100 / budgetBytes;
  const rounded = percent < .1 ? 'Less than 0.1' : number.format(percent);
  const difference = memoryLabel(Math.abs(budgetBytes - bytes));
  const balance = bytes > budgetBytes ? difference + ' over budget.' : difference + ' remaining.';
  return rounded + '% of 6 GiB. ' + balance;
}

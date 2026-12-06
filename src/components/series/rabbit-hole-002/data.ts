import sources from '../../../../experiments/from-tokens-to-silicon/chapter-01/07_rope_error_sources_summary.json';
import cache from '../../../../experiments/from-tokens-to-silicon/chapter-01/08_rope_cache_equivalence_summary.json';
import sweep from '../../../../experiments/from-tokens-to-silicon/chapter-01/09_rope_stability_sweep_summary.json';

export { sources, cache, sweep };

export const strategies = [
  { id: 'native_fp32', label: 'Native FP32', stroke: 'var(--rope-native)', dash: '0' },
  { id: 'position_rounding', label: 'Position rounding', stroke: 'var(--rope-position)', dash: '8 3' },
  { id: 'frequency_rounding', label: 'Frequency rounding', stroke: 'var(--rope-frequency)', dash: '3 3' },
  { id: 'phase_rounding', label: 'Phase rounding', stroke: 'var(--rope-phase)', dash: '10 3 2 3' },
  { id: 'trig_fp32', label: 'FP32 trigonometry', stroke: 'var(--rope-trig)', dash: '1 4' },
  { id: 'mixed_reference', label: 'Mixed reference', stroke: 'var(--rope-mixed)', dash: '5 3 1 3 1 3' },
] as const;

export function seriesAt(strategy: string, offset: number) {
  return sweep.by_strategy_and_offset.find(row => row.strategy === strategy && row.offset === offset)!;
}

export function offsetLabel(offset: number) {
  if (offset >= 1e9) return (offset / 1e9) + 'B';
  if (offset >= 1e6) return (offset / 1e6) + 'M';
  if (offset >= 1e3) return Math.round(offset / 1e3) + 'K';
  return String(offset);
}

export const reviewerStates = [
  'observing', 'investigating', 'contemplating', 'confused', 'satisfied', 'sleeping',
] as const;

export type ReviewerState = (typeof reviewerStates)[number];

export const reviewerCues = {
  observation: 'A suspicious observation.',
  mathematics: 'The mathematics says otherwise.',
  experiment: 'Naturally, I had to test it.',
  ongoing: 'Still in fieri.',
} as const;

export type ReviewerCue = keyof typeof reviewerCues;

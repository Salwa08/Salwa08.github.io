const counts = new Intl.NumberFormat('en-US');

export const formatCount = (value: number) => counts.format(value);
export const formatError = (value: number) => value === 0 ? '0' : value.toExponential(3);

export function percent(value: number | null, notMeasured: string) {
  return value === null ? notMeasured : `${Math.round(value * 1000) / 10}%`;
}

export function count(value: number | null, notMeasured: string) {
  return value === null ? notMeasured : value.toLocaleString("en-IN", { maximumFractionDigits: 2 });
}

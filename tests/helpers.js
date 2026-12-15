// Deterministic price series for tests.
export const flat = (n, v = 100) => Array.from({ length: n }, () => v);
export const line = (n, start, step) => Array.from({ length: n }, (_, i) => start + i * step);
export const ohlcv = (closes, vol = 1000) => ({
  opens: closes.map((c, i) => (i ? closes[i - 1] : c)),
  highs: closes.map((c) => c * 1.01),
  lows: closes.map((c) => c * 0.99),
  closes,
  volumes: closes.map(() => vol),
});

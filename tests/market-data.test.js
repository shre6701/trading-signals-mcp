import { test } from "node:test";
import assert from "node:assert/strict";
import { computePairSignal, computeRegime } from "../src/market-data.js";
import { flat, line } from "./helpers.js";

test("pairs: a spread far above its mean is SHORT_SPREAD", () => {
  const a = [...flat(80, 100), 120];
  const b = flat(81, 100);
  // tiny wiggle so the spread has non-zero variance
  a[10] = 100.5; a[20] = 99.5;
  const r = computePairSignal(a, b);
  assert.equal(r.signal, "SHORT_SPREAD");
  assert.ok(r.z_score > 2);
});

test("pairs: not enough history is reported, not guessed", () => {
  assert.equal(computePairSignal(flat(30), flat(30)).signal, "INSUFFICIENT_DATA");
});

test("regime: calm steady climb is TRENDING_UP", () => {
  const closes = line(25, 100, 0.3); // ~0.3%/day, very low volatility
  assert.equal(computeRegime(closes).regime, "TRENDING_UP");
});

test("regime: big daily swings are HIGH_VOL", () => {
  const closes = Array.from({ length: 25 }, (_, i) => (i % 2 ? 110 : 100));
  assert.equal(computeRegime(closes).regime, "HIGH_VOL");
});

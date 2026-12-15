import { test } from "node:test";
import assert from "node:assert/strict";
import { positionSize } from "../src/sizing.js";

test("risk 2% of 2L with an 8% stop on a 1,000 stock", () => {
  const r = positionSize({ capital: 200000, price: 1000, risk_pct: 2, stop_loss_pct: 8 });
  assert.equal(r.shares_to_buy, 50);       // 4,000 risk / 80 per share
  assert.equal(r.stop_loss_price, 920);
  assert.equal(r.capped_by_capital, false);
});

test("a tight stop never buys more than the capital allows", () => {
  const r = positionSize({ capital: 100000, price: 100, risk_pct: 2, stop_loss_pct: 0.5 });
  assert.equal(r.shares_to_buy, 1000);     // risk alone would say 4,000 shares (4L)
  assert.equal(r.capped_by_capital, true);
  assert.ok(r.position_value <= 100000);
});

test("bad inputs are rejected", () => {
  assert.throws(() => positionSize({ capital: 0, price: 100 }));
  assert.throws(() => positionSize({ capital: 1000, price: -1 }));
});

import { test } from "node:test";
import assert from "node:assert/strict";
import {
  sma, ema, momentumSignal, ema18Breakout, strategy8020,
  volumeAnalysis, adxStrategy, scanStock, multiScan,
} from "../src/strategies.js";
import { flat, line, ohlcv } from "./helpers.js";

test("sma and ema of a flat series equal the level", () => {
  assert.equal(sma(flat(50, 10), 20), 10);
  assert.equal(ema(flat(50, 10), 20), 10);
  assert.equal(sma([1, 2, 3], 5), null);
});

test("momentum: golden cross on the last bar is a BUY", () => {
  // 200 falling days, then a sharp rally: the 50-day average crosses
  // above the 200-day average somewhere in the rally.
  const closes = [...line(200, 200, -0.5), ...line(80, 100, 2)];
  let crossedAt = -1;
  for (let n = 201; n <= closes.length; n++) {
    if (momentumSignal(closes.slice(0, n)).signal === "BUY") { crossedAt = n; break; }
  }
  assert.ok(crossedAt > 0, "expected a BUY on the bar where SMA50 crosses SMA200");
  assert.equal(momentumSignal(closes.slice(0, crossedAt + 1)).signal, "BULLISH");
});

test("momentum needs 201 closes", () => {
  assert.equal(momentumSignal(flat(200)), null);
});

test("ema18 breakout: close jumping above the EMA is a BUY", () => {
  const closes = [...flat(30, 100), 99, 105];
  assert.equal(ema18Breakout(closes).signal, "BUY");
});

test("80/20: big bullish candle then a close below its low is a SELL", () => {
  const opens = [100, 100, 100], highs = [101, 110.5, 103], lows = [99, 99.5, 98], closes = [100, 110, 99];
  const r = strategy8020(opens, highs, lows, closes);
  assert.equal(r.trigger_candle, "BULLISH");
  assert.equal(r.signal, "SELL");
});

test("volume: 3x average volume on a 2% up day is BREAKOUT_VOLUME", () => {
  const volumes = [...flat(20, 1000), 3000];
  const closes = [...flat(20, 100), 102];
  assert.equal(volumeAnalysis(volumes, closes).signal, "BREAKOUT_VOLUME");
});

test("adx: a steady uptrend reads as TRENDING with +DI above -DI", () => {
  const c = line(60, 100, 1);
  const { highs, lows, closes } = ohlcv(c);
  const r = adxStrategy(highs, lows, closes);
  assert.equal(r.regime, "TRENDING");
  assert.equal(r.signal, "TREND_BUY");
});

test("adx: stays on the 0-100 scale and is low when price has no direction", () => {
  const up = ohlcv(line(60, 100, 1));
  const trend = adxStrategy(up.highs, up.lows, up.closes);
  assert.ok(trend.adx > 25 && trend.adx <= 100, `trend adx ${trend.adx}`);
  const zigzag = ohlcv(Array.from({ length: 120 }, (_, i) => 100 + (i % 2)));
  const range = adxStrategy(zigzag.highs, zigzag.lows, zigzag.closes);
  assert.ok(range.adx < 20, `range adx ${range.adx}`);
  assert.equal(range.regime, "RANGING");
});

test("multiScan ranks stocks with actionable signals first", () => {
  const quiet = { ticker: "QUIET", ...ohlcv(flat(250, 100)) };
  const loud = { ticker: "LOUD", ...ohlcv([...flat(249, 100), 104]) };
  loud.volumes[loud.volumes.length - 1] = 5000;
  const { summary, all } = multiScan([quiet, loud]);
  assert.equal(summary.total_scanned, 2);
  assert.equal(all[0].ticker, "LOUD");
  assert.ok(all[0].priority_score > all[1].priority_score);
});

test("scanStock returns every strategy when given 250 days", () => {
  const s = scanStock("X", ...Object.values(ohlcv(line(250, 100, 0.2))));
  assert.deepEqual(
    Object.keys(s.signals).sort(),
    ["adx", "ema18_breakout", "gold_impulse", "momentum", "strategy_8020", "volume"],
  );
});

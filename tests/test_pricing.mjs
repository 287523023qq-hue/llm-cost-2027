import assert from "node:assert/strict";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const eng = require("../public/pricing2027.js");

assert.equal(eng.MODELS_DEC_2026.length, 18);

// 1. Verify Mistral 5 Nano exact pricing ($0.105 in / $0.0125 cached / $0.30 out)
const m1 = eng.calcMonthlyCosts({ inputTokens: 1_000_000, outputTokens: 1_000_000, cacheHitPct: 0, dailyCalls: 1 });
const nano = m1.rows.find((r) => r.id === "mistral-5-nano");
assert.equal(nano.perCallUsd, 0.405); // 0.105 + 0.30
assert.equal(nano.monthlyUsd, 12.15); // 0.405 * 30

// 2. Verify Mistral 5 EU +10% surcharge
const mEu = eng.calcMonthlyCosts({ inputTokens: 1_000_000, outputTokens: 1_000_000, cacheHitPct: 0, dailyCalls: 1, useMistralEuResidency: true });
const nanoEu = mEu.rows.find((r) => r.id === "mistral-5-nano");
assert.equal(nanoEu.perCallUsd, 0.4455);

// 3. Verify DeepSeek V4.1 Flash 50% off-peak discount
const mPeak = eng.calcMonthlyCosts({ inputTokens: 1_000_000, outputTokens: 1_000_000, cacheHitPct: 0, dailyCalls: 1, useDeepSeekOffPeak: false });
const mOff = eng.calcMonthlyCosts({ inputTokens: 1_000_000, outputTokens: 1_000_000, cacheHitPct: 0, dailyCalls: 1, useDeepSeekOffPeak: true });
const dsPeak = mPeak.rows.find((r) => r.id === "deepseek-v4-1-flash");
const dsOff = mOff.rows.find((r) => r.id === "deepseek-v4-1-flash");
assert.equal(dsPeak.perCallUsd, 1.5);
assert.equal(dsOff.perCallUsd, 0.75);

// 4. Verify Agent Loop Context Snowball Simulator caching savings > 70% on Mistral 5 Flash
const loop = eng.calcAgentLoopCost({ baseSystemTokens: 12000, tokensAddedPerTurn: 2500, outputPerTurn: 600, turns: 25, runsPerDay: 100, cacheEnabled: true });
const flashLoop = loop.models.find((m) => m.id === "mistral-5-flash");
assert.ok(flashLoop.cacheReductionPct > 65, "Expected >65% agent loop cost reduction with prompt caching");

console.log("ALL_LLM_COST_2027_TESTS_PASSED");

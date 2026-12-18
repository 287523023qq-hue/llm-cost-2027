/**
 * AgentCost 2027 — Verified December 2026 LLM API Pricing, Prompt Caching & Agentic Loop Cost Engine
 *
 * All standard USD / 1M token prices sourced from December 2026 provider announcements
 * (including Mistral 5 Nano & Flash launched Dec 2026, OpenAI GPT-6.3, Claude 5.5, Gemini 4, DeepSeek V4.1, Qwen4).
 */
(function (global) {
  const MODELS_DEC_2026 = [
    // Mistral 5 (Launched Dec 2026 — 1M Context, 88% Cache Discount, +10% EU Data Residency)
    { id: "mistral-5-nano", provider: "Mistral", name: "Mistral 5 Nano (95B/7B MoE)", context: "1M", input: 0.105, cached: 0.0125, output: 0.30, batchDiscount: 0.50, euSurcharge: 0.10, tag: "NEW DEC 2026" },
    { id: "mistral-5-flash", provider: "Mistral", name: "Mistral 5 Flash (422B/24B MoE)", context: "1M", input: 0.21, cached: 0.025, output: 0.60, batchDiscount: 0.50, euSurcharge: 0.10, tag: "NEW DEC 2026" },
    // OpenAI GPT-6 Series
    { id: "gpt-6-3-astra", provider: "OpenAI", name: "GPT-6.3 Astra (Flagship)", context: "1M", input: 8.00, cached: 0.40, output: 40.00, batchDiscount: 0.50, tag: "FLAGSHIP" },
    { id: "gpt-6-2-sol", provider: "OpenAI", name: "GPT-6.2 Sol", context: "512K", input: 2.00, cached: 0.10, output: 10.00, batchDiscount: 0.50, tag: "BALANCED" },
    { id: "gpt-6-1-terra", provider: "OpenAI", name: "GPT-6.1 Terra", context: "256K", input: 1.00, cached: 0.05, output: 5.00, batchDiscount: 0.50, tag: "WORKHORSE" },
    { id: "gpt-6-luna", provider: "OpenAI", name: "GPT-6 Luna", context: "256K", input: 0.10, cached: 0.01, output: 0.50, batchDiscount: 0.50, tag: "BUDGET" },
    // Anthropic Claude 5 Series
    { id: "claude-fable-5-2", provider: "Anthropic", name: "Claude Fable 5.2", context: "1M", input: 8.00, cached: 0.20, output: 40.00, batchDiscount: 0.50, tag: "FLAGSHIP" },
    { id: "claude-opus-5-5", provider: "Anthropic", name: "Claude Opus 5.5", context: "1M", input: 4.00, cached: 0.20, output: 20.00, batchDiscount: 0.50, tag: "REASONING" },
    { id: "claude-sonnet-5-5", provider: "Anthropic", name: "Claude Sonnet 5.5", context: "1M", input: 2.00, cached: 0.10, output: 10.00, batchDiscount: 0.50, tag: "CODING" },
    { id: "claude-haiku-5-5", provider: "Anthropic", name: "Claude Haiku 5.5", context: "200K", input: 0.10, cached: 0.01, output: 0.50, batchDiscount: 0.50, tag: "FAST" },
    // Google Gemini 4 Series
    { id: "gemini-4-carbon", provider: "Google", name: "Gemini 4 Carbon", context: "2M", input: 4.00, cached: 0.20, output: 20.00, batchDiscount: 0.50, tag: "REASONING" },
    { id: "gemini-4-neon", provider: "Google", name: "Gemini 4 Neon", context: "2M", input: 3.00, cached: 0.30, output: 15.00, batchDiscount: 0.50, tag: "MULTIMODAL" },
    { id: "gemini-4-hydrogen", provider: "Google", name: "Gemini 4 Hydrogen", context: "2M", input: 1.50, cached: 0.15, output: 7.50, batchDiscount: 0.50, tag: "BALANCED" },
    { id: "gemini-3-8-flash", provider: "Google", name: "Gemini 3.8 Flash", context: "1M", input: 0.75, cached: 0.075, output: 3.75, batchDiscount: 0.50, tag: "FAST" },
    // DeepSeek V4 Series (Peak vs 50% Off-Peak!)
    { id: "deepseek-v4-pro", provider: "DeepSeek", name: "DeepSeek V4 Pro", context: "256K", input: 1.32, cached: 0.044, output: 3.96, offPeakDiscount: 0.50, tag: "OFF-PEAK 50%" },
    { id: "deepseek-v4-1-flash", provider: "DeepSeek", name: "DeepSeek V4.1 Flash", context: "256K", input: 0.30, cached: 0.006, output: 1.20, offPeakDiscount: 0.50, tag: "ULTRA CACHE" },
    // Alibaba Qwen4 Series
    { id: "qwen4-max", provider: "Alibaba", name: "Qwen4-Max", context: "1M", input: 1.50, cached: 0.15, output: 4.50, batchDiscount: 0.50, tag: "FLAGSHIP" },
    { id: "qwen4-35b-a3b", provider: "Alibaba", name: "Qwen4-35B-A3B (Hosted)", context: "256K", input: 0.06, cached: 0.006, output: 0.36, batchDiscount: 0.50, tag: "LOWEST COST" },
  ];

  function r4(n) { return Math.round((Number(n) + Number.EPSILON) * 10000) / 10000; }
  function r2(n) { return Math.round((Number(n) + Number.EPSILON) * 100) / 100; }

  /**
   * Compute standard monthly / per-call API cost across all models with caching, batch, off-peak & EU options.
   */
  function calcMonthlyCosts({
    inputTokens = 25000,
    outputTokens = 1500,
    cacheHitPct = 70,
    dailyCalls = 1000,
    useBatch = false,
    useDeepSeekOffPeak = false,
    useMistralEuResidency = false,
  } = {}) {
    const inp = Math.max(0, Number(inputTokens) || 0);
    const out = Math.max(0, Number(outputTokens) || 0);
    const hit = Math.max(0, Math.min(100, Number(cacheHitPct) || 0)) / 100;
    const callsMonth = Math.max(1, Number(dailyCalls) || 1) * 30;

    const uncachedInp = inp * (1 - hit);
    const cachedInp = inp * hit;

    const rows = MODELS_DEC_2026.map((m) => {
      let mult = 1.0;
      if (useBatch && m.batchDiscount) mult *= (1 - m.batchDiscount);
      if (useDeepSeekOffPeak && m.offPeakDiscount) mult *= (1 - m.offPeakDiscount);
      if (useMistralEuResidency && m.euSurcharge) mult *= (1 + m.euSurcharge);

      const perCallNoCache = ((inp / 1e6) * m.input + (out / 1e6) * m.output) * mult;
      const perCallCached = ((uncachedInp / 1e6) * m.input + (cachedInp / 1e6) * m.cached + (out / 1e6) * m.output) * mult;
      const monthlyNoCache = r2(perCallNoCache * callsMonth);
      const monthlyCached = r2(perCallCached * callsMonth);
      const cacheSavingsPct = monthlyNoCache > 0 ? r2(((monthlyNoCache - monthlyCached) / monthlyNoCache) * 100) : 0;

      return {
        ...m,
        perCallUsd: r4(perCallCached),
        monthlyNoCacheUsd: monthlyNoCache,
        monthlyUsd: monthlyCached,
        cacheSavingsUsd: r2(Math.max(0, monthlyNoCache - monthlyCached)),
        cacheSavingsPct,
      };
    });

    rows.sort((a, b) => a.monthlyUsd - b.monthlyUsd);
    return { inputTokens: inp, outputTokens: out, cacheHitPct: r2(hit * 100), callsMonth, rows };
  }

  /**
   * Agentic Loop Context Snowball Simulator:
   * Simulates an autonomous multi-turn agent (e.g., 25 turns) where base prompt + accumulated history grows every step.
   */
  function calcAgentLoopCost({
    baseSystemTokens = 12000,
    tokensAddedPerTurn = 2500,
    outputPerTurn = 800,
    turns = 25,
    runsPerDay = 200,
    cacheEnabled = true,
  } = {}) {
    const base = Math.max(0, Number(baseSystemTokens) || 0);
    const stepAdd = Math.max(0, Number(tokensAddedPerTurn) || 0);
    const outTurn = Math.max(0, Number(outputPerTurn) || 0);
    const T = Math.max(1, Math.min(200, Math.floor(Number(turns) || 25)));
    const monthlyRuns = Math.max(1, Number(runsPerDay) || 1) * 30;

    // On turn t (0..T-1):
    // Fresh uncached tokens: turn 0 sends `base`; subsequent turns send `stepAdd` as new suffix while previous context is cached!
    let totalFreshInp = 0;
    let totalCachedInp = 0;
    let totalOut = T * outTurn;

    for (let t = 0; t < T; t++) {
      const priorContext = base + t * stepAdd;
      if (cacheEnabled && t > 0) {
        totalCachedInp += priorContext;
        totalFreshInp += stepAdd;
      } else {
        totalFreshInp += priorContext + (t > 0 ? stepAdd : 0);
      }
    }

    const models = MODELS_DEC_2026.map((m) => {
      const perRun = r4((totalFreshInp / 1e6) * m.input + (totalCachedInp / 1e6) * m.cached + (totalOut / 1e6) * m.output);
      const perRunNoCache = r4(((totalFreshInp + totalCachedInp) / 1e6) * m.input + (totalOut / 1e6) * m.output);
      return {
        id: m.id,
        provider: m.provider,
        name: m.name,
        perRunUsd: perRun,
        perRunNoCacheUsd: perRunNoCache,
        monthlyUsd: r2(perRun * monthlyRuns),
        monthlyNoCacheUsd: r2(perRunNoCache * monthlyRuns),
        cacheReductionPct: perRunNoCache > 0 ? r2(((perRunNoCache - perRun) / perRunNoCache) * 100) : 0,
      };
    }).sort((a, b) => a.monthlyUsd - b.monthlyUsd);

    return {
      turns: T,
      totalInputTokensPerRun: totalFreshInp + totalCachedInp,
      totalCachedTokensPerRun: totalCachedInp,
      totalOutputTokensPerRun: totalOut,
      monthlyRuns,
      models,
    };
  }

  const api = { MODELS_DEC_2026, calcMonthlyCosts, calcAgentLoopCost };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else global.AgentCost2027 = api;
})(typeof window !== "undefined" ? window : globalThis);

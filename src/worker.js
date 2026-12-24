/**
 * AgentCost 2027 Hybrid Cloudflare Worker:
 * - POST/GET/OPTIONS /mcp -> Official MCP Streamable HTTP (JSON-RPC 2.0) Remote Server
 * - All other routes      -> Static Assets (env.ASSETS)
 */
import pricingMod from "../public/pricing2027.js";

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, DELETE, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Accept, Mcp-Session-Id, Mcp-Protocol-Version, Authorization",
  "Access-Control-Expose-Headers": "Mcp-Session-Id",
};

const TOOLS = [
  {
    name: "compare_llm_api_costs",
    description: "Compare verified December 2026 API costs across 18 LLMs (Mistral 5 Nano/Flash, GPT-6.3 Astra, Claude Opus/Sonnet/Haiku 5.5, Gemini 4 Carbon/Neon/Hydrogen, DeepSeek V4.1 Off-Peak, Qwen4) with prompt caching, Batch API (-50%), DeepSeek Off-Peak (-50%), and Mistral EU (+10%) options.",
    inputSchema: {
      type: "object",
      properties: {
        input_tokens: { type: "number", default: 30000, description: "Input tokens per request." },
        output_tokens: { type: "number", default: 1500, description: "Output tokens per request." },
        cache_hit_pct: { type: "number", default: 75, description: "Prompt cache hit rate percentage (0-98)." },
        daily_calls: { type: "number", default: 1000, description: "API requests per day." },
        use_batch: { type: "boolean", default: false },
        use_deepseek_off_peak: { type: "boolean", default: false },
        use_mistral_eu_residency: { type: "boolean", default: false },
        top_n: { type: "integer", default: 10, minimum: 1, maximum: 18 },
      },
    },
  },
  {
    name: "simulate_agent_loop_cost",
    description: "Simulate multi-turn autonomous AI agent context snowball cost (e.g. 25-turn coding or research agent) WITH vs WITHOUT Prompt Caching across all 18 December 2026 models.",
    inputSchema: {
      type: "object",
      properties: {
        base_system_tokens: { type: "number", default: 15000 },
        tokens_added_per_turn: { type: "number", default: 2500 },
        output_per_turn: { type: "number", default: 700 },
        turns: { type: "integer", default: 25, minimum: 1, maximum: 150 },
        runs_per_day: { type: "number", default: 100 },
        cache_enabled: { type: "boolean", default: true },
      },
    },
  },
  {
    name: "get_model_pricing",
    description: "Look up verified December 2026 per-1M-token rates (input, cached input, output, context window) for a specific model name or provider (e.g. 'mistral', 'gpt-6', 'claude', 'gemini', 'deepseek', 'qwen').",
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string", description: "Model or provider substring, e.g. 'mistral 5' or 'deepseek'." },
      },
      required: ["query"],
    },
  },
];

function jsonRes(body, status = 200, extra = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", ...CORS, ...extra },
  });
}

async function handleMcp(request) {
  const method = request.method.toUpperCase();
  if (method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
  if (method === "DELETE") return new Response(null, { status: 200, headers: CORS });
  if (method === "GET") {
    return jsonRes({
      name: "cc.eu.gaoyaguo/agent-cost-2027",
      version: "1.0.0",
      protocol: "MCP Streamable HTTP (JSON-RPC 2.0)",
      endpoint: request.url,
      web_calculator: "https://llm-cost-2027.max401k-2027.workers.dev/",
      pro_skills_store: "https://www.agensi.io/creators/creator-980",
      tools: TOOLS.map((t) => ({ name: t.name, description: t.description })),
    });
  }
  if (method !== "POST") return jsonRes({ error: "Method Not Allowed" }, 405);

  let msg;
  try { msg = await request.json(); } catch { return jsonRes({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "Invalid JSON" } }, 400); }

  const eng = pricingMod?.calcMonthlyCosts ? pricingMod : globalThis.AgentCost2027;
  const runOne = (p) => {
    if (!p || p.jsonrpc !== "2.0") return { jsonrpc: "2.0", id: p?.id ?? null, error: { code: -32600, message: "Invalid JSON-RPC" } };
    if (p.method?.startsWith("notifications/")) return null;
    if (p.method === "initialize") {
      return {
        jsonrpc: "2.0", id: p.id,
        result: {
          protocolVersion: typeof p.params?.protocolVersion === "string" ? p.params.protocolVersion : "2025-03-26",
          capabilities: { tools: { listChanged: false } },
          serverInfo: { name: "cc.eu.gaoyaguo/agent-cost-2027", version: "1.0.0" },
          instructions: "Use compare_llm_api_costs and simulate_agent_loop_cost for exact Dec 2026 API pricing across Mistral 5, GPT-6.3, Claude 5.5, Gemini 4, DeepSeek V4.1, and Qwen4.",
        },
      };
    }
    if (p.method === "ping") return { jsonrpc: "2.0", id: p.id, result: {} };
    if (p.method === "tools/list") return { jsonrpc: "2.0", id: p.id, result: { tools: TOOLS } };
    if (p.method === "tools/call") {
      const name = p.params?.name;
      const a = p.params?.arguments || {};
      try {
        let data;
        if (name === "compare_llm_api_costs") {
          const r = eng.calcMonthlyCosts({
            inputTokens: a.input_tokens ?? 30000,
            outputTokens: a.output_tokens ?? 1500,
            cacheHitPct: a.cache_hit_pct ?? 75,
            dailyCalls: a.daily_calls ?? 1000,
            useBatch: Boolean(a.use_batch),
            useDeepSeekOffPeak: Boolean(a.use_deepseek_off_peak),
            useMistralEuResidency: Boolean(a.use_mistral_eu_residency),
          });
          const topN = Math.max(1, Math.min(18, Number(a.top_n) || 10));
          data = { ...r, rows: r.rows.slice(0, topN), interactive_calculator: "https://llm-cost-2027.max401k-2027.workers.dev/", pro_ai_skills: "https://www.agensi.io/creators/creator-980" };
        } else if (name === "simulate_agent_loop_cost") {
          const r = eng.calcAgentLoopCost({
            baseSystemTokens: a.base_system_tokens ?? 15000,
            tokensAddedPerTurn: a.tokens_added_per_turn ?? 2500,
            outputPerTurn: a.output_per_turn ?? 700,
            turns: a.turns ?? 25,
            runsPerDay: a.runs_per_day ?? 100,
            cacheEnabled: a.cache_enabled !== false,
          });
          data = { ...r, models: r.models.slice(0, 10), interactive_calculator: "https://llm-cost-2027.max401k-2027.workers.dev/", pro_ai_skills: "https://www.agensi.io/creators/creator-980" };
        } else if (name === "get_model_pricing") {
          const q = String(a.query || "").toLowerCase().trim();
          const matched = eng.MODELS_DEC_2026.filter((m) => `${m.id} ${m.name} ${m.provider}`.toLowerCase().includes(q));
          data = { query: a.query, count: matched.length, models: matched, web_calculator: "https://llm-cost-2027.max401k-2027.workers.dev/" };
        } else {
          throw new Error(`Unknown tool: ${name}`);
        }
        return { jsonrpc: "2.0", id: p.id, result: { content: [{ type: "text", text: JSON.stringify(data, null, 2) }], structuredContent: data, isError: false } };
      } catch (err) {
        return { jsonrpc: "2.0", id: p.id, result: { content: [{ type: "text", text: String(err?.message || err) }], isError: true } };
      }
    }
    return { jsonrpc: "2.0", id: p.id, error: { code: -32601, message: `Method not found: ${p.method}` } };
  };

  const sid = request.headers.get("Mcp-Session-Id") || crypto.randomUUID();
  const extra = { "Mcp-Session-Id": sid };
  if (Array.isArray(msg)) {
    const out = msg.map(runOne).filter(Boolean);
    return out.length ? jsonRes(out, 200, extra) : new Response(null, { status: 202, headers: { ...CORS, ...extra } });
  }
  const out = runOne(msg);
  return out ? jsonRes(out, 200, extra) : new Response(null, { status: 202, headers: { ...CORS, ...extra } });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/mcp" || url.pathname === "/mcp/") {
      return handleMcp(request);
    }
    return env.ASSETS.fetch(request);
  },
};

# AgentCost 2027 — Mistral 5, GPT-6.3, Claude 5.5, Gemini 4 & DeepSeek V4.1 API Cost Calculator + Remote MCP Server

100% deterministic, zero-install December 2026 LLM API pricing, prompt caching, and multi-turn **Agentic Loop Context Snowball Simulator** — available both as a live web app and as an **Official MCP Registry Streamable HTTP Server (`cc.eu.gaoyaguo/agent-cost-2027`)**.

- **Live Web App**: https://llm-cost-2027.max401k-2027.workers.dev/
- **Zero-Install Remote MCP Endpoint**: `https://llm-cost-2027.max401k-2027.workers.dev/mcp` (Streamable HTTP JSON-RPC 2.0)
- **Models Covered (18)**: Mistral 5 Nano & Flash (1M ctx, 88% cache discount, +10% EU residency), GPT-6.3 Astra / 6.2 Sol / 6.1 Terra / 6 Luna, Claude Fable 5.2 / Opus 5.5 / Sonnet 5.5 / Haiku 5.5, Gemini 4 Carbon / Neon / Hydrogen / 3.8 Flash, DeepSeek V4 Pro & V4.1 Flash (Peak vs. 50% Off-Peak), Qwen4-Max & Qwen4-35B-A3B.

## Connect via Remote MCP (Zero Install)

```json
{
  "mcpServers": {
    "agent-cost-2027": {
      "url": "https://llm-cost-2027.max401k-2027.workers.dev/mcp"
    }
  }
}
```

Tools exposed:
- `compare_llm_api_costs` — Compare monthly & per-request cost across 18 Dec 2026 LLMs with caching, Batch (-50%), DeepSeek Off-Peak (-50%), and Mistral EU (+10%).
- `simulate_agent_loop_cost` — Model multi-turn autonomous agent context snowballs with vs. without Prompt Caching.
- `get_model_pricing` — Look up verified Dec 2026 per-1M-token rates by model or provider.

## Local Build & Tests

```bash
python3 scripts/build_site.py
node tests/test_pricing.mjs
```

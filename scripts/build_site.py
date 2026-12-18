#!/usr/bin/env python3
"""Build AgentCost 2027 — Breakout Dec 2026 LLM API Pricing, Prompt Caching & Agent Loop Cost Calculator.

Targets live Dec 18, 2026 breakout models: Mistral 5 Nano & Flash (1M ctx), GPT-6.3 Astra,
Claude Opus/Sonnet/Haiku 5.5, Gemini 4 Carbon/Neon/Hydrogen, DeepSeek V4.1 Flash (Peak vs Off-Peak), Qwen4.
"""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path("/Users/guopeng/.gemini/antigravity/scratch/llm-cost-2027")
PUBLIC = ROOT / "public"
BASE = "https://llm-cost-2027.max401k-2027.workers.dev"
INDEXNOW_KEY = "7f4c9a2e8b1d4f6a9c3e5b7d2a8f1c4e"
TODAY = "2026-12-18"
AGENSI_STORE = "https://www.agensi.io/creators/creator-980"

CSS = """
:root {
  --bg: #09090b;
  --surface: #111114;
  --surface-2: #18181b;
  --fg: #f4f4f5;
  --muted: #a1a1aa;
  --accent: #10b981;
  --accent-dim: rgba(16, 185, 129, 0.14);
  --warn: #f59e0b;
  --border: rgba(255, 255, 255, 0.09);
}
* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0;
  background: var(--bg); color: var(--fg);
  font-family: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, sans-serif;
  line-height: 1.65; -webkit-font-smoothing: antialiased;
}
code, .mono { font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace; }
a { color: #34d399; text-decoration: none; }
a:hover { text-decoration: underline; }
a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible {
  outline: 2px solid var(--accent); outline-offset: 2px;
}
.wrap { max-width: 1120px; margin: 0 auto; padding: 20px 20px 72px; }
header.top {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
  gap: 12px; padding-bottom: 16px; margin-bottom: 26px;
  border-bottom: 1px solid var(--border);
}
.brand { display: inline-flex; align-items: center; gap: 10px; font-weight: 700; color: var(--fg); font-size: 16px; }
.nav { display: flex; flex-wrap: wrap; gap: 8px; font-size: 14px; }
.nav a { color: var(--muted); padding: 6px 10px; border-radius: 8px; transition: background .15s ease, color .15s ease; }
.nav a:hover, .nav a.active { color: var(--fg); background: rgba(255,255,255,0.07); text-decoration: none; font-weight: 600; }
h1 { font-size: clamp(28px, 4vw, 40px); line-height: 1.15; letter-spacing: -0.025em; margin: 10px 0 12px; }
h2 { font-size: 20px; letter-spacing: -0.015em; margin: 0 0 12px; }
h3 { font-size: 16px; margin: 16px 0 8px; }
.lead { color: var(--muted); font-size: 16px; max-width: 780px; margin: 0 0 24px; }
.pill {
  display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px;
  font-size: 12px; font-weight: 600; background: var(--accent-dim); color: #6ee7b7; border: 1px solid rgba(16,185,129,0.28);
}
.pill-new { background: rgba(245,158,11,0.16); color: #fcd34d; border-color: rgba(245,158,11,0.34); }
.card {
  background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
  padding: 20px; box-shadow: 0 1px 2px rgba(0,0,0,0.35);
}
.bento { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); gap: 18px; }
.span-7 { grid-column: span 7; }
.span-5 { grid-column: span 5; }
.span-6 { grid-column: span 6; }
.span-12 { grid-column: span 12; }
@media (max-width: 840px) { .span-7, .span-5, .span-6 { grid-column: span 12; } }
.form-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
@media (max-width: 600px) { .form-grid { grid-template-columns: 1fr; } }
label { display: block; font-size: 13px; font-weight: 600; color: var(--muted); margin-bottom: 5px; }
input[type="number"], select {
  width: 100%; background: #0c0c0f; color: var(--fg); border: 1px solid var(--border);
  border-radius: 10px; padding: 10px 12px; font-size: 15px; font-family: inherit;
}
.checks { display: flex; flex-wrap: wrap; gap: 14px; margin: 14px 0 8px; font-size: 13px; color: var(--fg); }
.checks label { display: inline-flex; align-items: center; gap: 6px; margin: 0; cursor: pointer; color: var(--fg); }
.kpi-row { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin: 16px 0; }
@media (max-width: 640px) { .kpi-row { grid-template-columns: 1fr; } }
.kpi { background: #0c0c0f; border: 1px solid var(--border); border-radius: 12px; padding: 14px; }
.kpi .lbl { font-size: 12px; color: var(--muted); }
.kpi .val { font-size: 22px; font-weight: 700; margin-top: 4px; font-family: "JetBrains Mono", monospace; }
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 8px;
  padding: 10px 15px; border-radius: 10px; font-size: 14px; font-weight: 600; cursor: pointer;
  border: 1px solid var(--border); background: var(--surface-2); color: var(--fg);
  transition: transform .15s ease, background .15s ease;
}
.btn:hover { background: #27272a; color: #f4f4f5; text-decoration: none; }
.btn:active { transform: scale(0.98); }
.btn-primary { background: #10b981; color: #052e16; border-color: transparent; }
.btn-primary:hover { background: #34d399; color: #052e16; }
table { width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 10px; }
th, td { text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--border); }
th { font-size: 12px; text-transform: uppercase; letter-spacing: 0.03em; color: var(--muted); background: #0c0c0f; }
.prose p { color: var(--muted); margin: 0 0 12px; font-size: 15px; }
.prose ul { color: var(--muted); padding-left: 20px; margin: 0 0 14px; font-size: 15px; }
footer {
  margin-top: 56px; padding-top: 20px; border-top: 1px solid var(--border);
  display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px;
  font-size: 13px; color: var(--muted);
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
}
"""

SVG_LOGO = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>'


def layout(title: str, desc: str, slug: str, active: str, body: str, ld: list[dict] | None = None, load_js: bool = True) -> str:
    canonical = f"{BASE}{slug}"
    ld_html = "\n".join(f'  <script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    js_tag = '  <script src="/pricing2027.js"></script>' if load_js else ""
    nav = [
        ("home", "/", "18-Model Calculator"),
        ("m5", "/mistral-5-pricing/", "Mistral 5 Pricing"),
        ("ds", "/deepseek-v4-off-peak/", "DeepSeek V4 Off-Peak"),
        ("vs", "/gpt-6-3-vs-claude-5-5-vs-gemini-4/", "GPT-6.3 vs Claude vs Gemini"),
        ("guide", "/agent-loop-cost-guide/", "Agent Loop Guide"),
    ]
    nav_html = "\n".join(f'<a href="{h}" class="{"active" if active == k else ""}">{l}</a>' for k, h, l in nav)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <link rel="canonical" href="{canonical}" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:url" content="{canonical}" />
  <meta property="og:type" content="website" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>{CSS}</style>
{ld_html}
</head>
<body>
  <div class="wrap">
    <header class="top">
      <a class="brand" href="/">{SVG_LOGO}<span>AgentCost 2027</span></a>
      <nav class="nav" aria-label="Main navigation">
        {nav_html}
        <a href="{AGENSI_STORE}" target="_blank" rel="noopener">Pro AI Skills</a>
      </nav>
    </header>
    <main>
{body}
    </main>
    <footer>
      <span>© 2026–2027 AgentCost 2027 · Verified Dec 2026 LLM API Pricing &amp; Agentic Loop Estimator</span>
      <span><a href="/about/">About</a> · <a href="/contact/">Contact</a> · <a href="/privacy/">Privacy Policy</a> · <a href="{AGENSI_STORE}" target="_blank" rel="noopener">Agensi Pro Store</a></span>
    </footer>
  </div>
{js_tag}
</body>
</html>
"""


def write_page(rel: str, content: str) -> None:
    p = PUBLIC / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def build_home() -> None:
    body = f"""
      <span class="pill pill-new">Updated Dec 18, 2026 · Includes Brand-New Mistral 5 Nano &amp; Flash (1M Context)</span>
      <h1>Mistral 5, GPT-6.3, Claude 5.5 &amp; Gemini 4 API Cost &amp; Agent Loop Calculator</h1>
      <p class="lead">Compare real December 2026 API costs across 18 frontier and efficiency models with exact prompt caching, Batch API (50% off), DeepSeek Off-Peak (50% off), Mistral EU Residency (+10%), and a multi-turn <strong>Agentic Loop Context Snowball Simulator</strong>.</p>

      <div class="bento">
        <section class="card span-7">
          <h2>1. Production API Workload &amp; Prompt Caching Calculator</h2>
          <div class="form-grid">
            <div><label for="c-in">Input Tokens / Request</label><input id="c-in" type="number" min="0" step="1000" value="30000" /></div>
            <div><label for="c-out">Output Tokens / Request</label><input id="c-out" type="number" min="0" step="100" value="1500" /></div>
            <div><label for="c-hit">Prompt Cache Hit Rate (%)</label><input id="c-hit" type="number" min="0" max="98" step="5" value="75" /></div>
            <div><label for="c-calls">Requests / Day</label><input id="c-calls" type="number" min="1" step="100" value="2000" /></div>
          </div>
          <div class="checks">
            <label><input id="c-batch" type="checkbox" /> Batch API (-50%)</label>
            <label><input id="c-offpeak" type="checkbox" /> DeepSeek Off-Peak (-50%)</label>
            <label><input id="c-eu" type="checkbox" /> Mistral EU Data Residency (+10%)</label>
          </div>
          <div class="kpi-row">
            <div class="kpi"><div class="lbl">Cheapest Monthly Option</div><div class="val" id="k-cheap" style="color:#34d399;">—</div></div>
            <div class="kpi"><div class="lbl">Mistral 5 Flash / Month</div><div class="val" id="k-m5f">—</div></div>
            <div class="kpi"><div class="lbl">GPT-6.3 Astra / Month</div><div class="val" id="k-gpt">—</div></div>
          </div>
          <div style="display:flex;flex-wrap:wrap;gap:10px;">
            <button type="button" class="btn btn-primary" id="btn-csv">Export 18-Model CSV</button>
            <button type="button" class="btn" id="btn-md">Copy Markdown Table (Slack / Notion)</button>
          </div>
        </section>

        <section class="card span-5">
          <h2>2. Agentic Loop Context Snowball Simulator</h2>
          <p style="font-size:13px;color:var(--muted);margin-top:0;">Autonomous coding &amp; research agents re-send growing tool history on every turn (quadratic token blowup). Model a multi-turn agent run:</p>
          <div class="form-grid">
            <div><label for="a-base">Base System + Repo Context</label><input id="a-base" type="number" step="1000" value="15000" /></div>
            <div><label for="a-step">Tool Output Added / Turn</label><input id="a-step" type="number" step="500" value="2500" /></div>
            <div><label for="a-turns">Turns per Agent Run</label><input id="a-turns" type="number" min="1" max="100" value="25" /></div>
            <div><label for="a-runs">Agent Runs / Day</label><input id="a-runs" type="number" min="1" step="10" value="100" /></div>
          </div>
          <div id="a-summary" style="margin-top:12px;"></div>
        </section>

        <section class="card span-12">
          <h2>Live 18-Model December 2026 Comparison Table (Sorted Lowest to Highest Monthly Cost)</h2>
          <div style="overflow-x:auto;">
            <table>
              <thead><tr><th>Model</th><th>Provider</th><th>Context</th><th>In / Cached / Out ($/1M)</th><th>Cost / Req</th><th>Monthly (No Cache)</th><th>Monthly (With Cache)</th><th>Cache Savings</th></tr></thead>
              <tbody id="c-tbody"></tbody>
            </table>
          </div>
        </section>

        <section class="card span-12" style="border-color:rgba(16,185,129,0.35);">
          <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:14px;">
            <div>
              <h2 style="margin:0 0 4px;">Need Ready-to-Run AI Agent Skills for Claude Code, Cursor &amp; Codex?</h2>
              <p style="margin:0;font-size:14px;color:var(--muted);">Save hours of prompt iteration with our verified production skill packs on Agensi (instant Stripe checkout, `$3.99–$9.99`).</p>
            </div>
            <a class="btn btn-primary" href="{AGENSI_STORE}" target="_blank" rel="noopener">Browse Verified AI Skills →</a>
          </div>
        </section>
      </div>

      <script>
      window.addEventListener('DOMContentLoaded', () => {{
        const el = k => document.getElementById(k);
        const fUsd = n => '$' + Number(n).toLocaleString('en-US', {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
        let lastRes = null;

        function renderMain() {{
          const r = AgentCost2027.calcMonthlyCosts({{
            inputTokens: Number(el('c-in').value),
            outputTokens: Number(el('c-out').value),
            cacheHitPct: Number(el('c-hit').value),
            dailyCalls: Number(el('c-calls').value),
            useBatch: el('c-batch').checked,
            useDeepSeekOffPeak: el('c-offpeak').checked,
            useMistralEuResidency: el('c-eu').checked,
          }});
          lastRes = r;
          el('k-cheap').textContent = fUsd(r.rows[0].monthlyUsd);
          el('k-m5f').textContent = fUsd(r.rows.find(x => x.id === 'mistral-5-flash').monthlyUsd);
          el('k-gpt').textContent = fUsd(r.rows.find(x => x.id === 'gpt-6-3-astra').monthlyUsd);

          el('c-tbody').innerHTML = r.rows.map(m => `
            <tr>
              <td><strong>${{m.name}}</strong> ${{m.tag === 'NEW DEC 2026' ? '<span class="pill pill-new" style="font-size:10px;padding:2px 6px;">NEW</span>' : ''}}</td>
              <td>${{m.provider}}</td>
              <td class="mono">${{m.context}}</td>
              <td class="mono">$${{m.input}} / $${{m.cached}} / $${{m.output}}</td>
              <td class="mono">$${{m.perCallUsd.toFixed(4)}}</td>
              <td class="mono" style="color:var(--muted);">${{fUsd(m.monthlyNoCacheUsd)}}</td>
              <td class="mono" style="color:#34d399;font-weight:700;">${{fUsd(m.monthlyUsd)}}</td>
              <td class="mono">-${{m.cacheSavingsPct}}%</td>
            </tr>
          `).join('');
        }}

        function renderAgent() {{
          const a = AgentCost2027.calcAgentLoopCost({{
            baseSystemTokens: Number(el('a-base').value),
            tokensAddedPerTurn: Number(el('a-step').value),
            outputPerTurn: 700,
            turns: Number(el('a-turns').value),
            runsPerDay: Number(el('a-runs').value),
            cacheEnabled: true,
          }});
          const picks = ['mistral-5-nano', 'mistral-5-flash', 'deepseek-v4-1-flash', 'claude-sonnet-5-5', 'gpt-6-3-astra']
            .map(id => a.models.find(m => m.id === id)).filter(Boolean);
          el('a-summary').innerHTML = `
            <div style="font-size:12px;color:var(--muted);margin-bottom:8px;">Each ${{a.turns}}-turn run processes <strong class="mono">${{(a.totalInputTokensPerRun/1000).toFixed(0)}}K</strong> total input tokens (${{Math.round(a.totalCachedTokensPerRun/a.totalInputTokensPerRun*100)}}% cached).</div>
            <div style="display:grid;gap:6px;font-size:13px;">
              ${{picks.map(p => `<div style="display:flex;justify-content:space-between;padding:7px 10px;background:#0c0c0f;border:1px solid var(--border);border-radius:8px;"><span>${{p.name}}</span><span class="mono" style="color:#34d399;"><strong>${{fUsd(p.monthlyUsd)}}/mo</strong> <span style="color:var(--muted);">(-${{p.cacheReductionPct}}%)</span></span></div>`).join('')}}
            </div>
          `;
        }}

        ['c-in','c-out','c-hit','c-calls','c-batch','c-offpeak','c-eu'].forEach(k => el(k).addEventListener('input', renderMain));
        ['a-base','a-step','a-turns','a-runs'].forEach(k => el(k).addEventListener('input', renderAgent));

        el('btn-csv').addEventListener('click', () => {{
          if (!lastRes) return;
          const lines = ['Model,Provider,Context,InputPer1M,CachedPer1M,OutputPer1M,CostPerReq,MonthlyNoCache,MonthlyCached', ...lastRes.rows.map(m => [`"${{m.name}}"`,m.provider,m.context,m.input,m.cached,m.output,m.perCallUsd,m.monthlyNoCacheUsd,m.monthlyUsd].join(','))];
          const a = document.createElement('a');
          a.href = URL.createObjectURL(new Blob([lines.join('\\n')], {{ type: 'text/csv;charset=utf-8' }}));
          a.download = 'dec-2026-llm-api-costs.csv';
          a.click();
        }});
        el('btn-md').addEventListener('click', () => {{
          if (!lastRes) return;
          const md = ['| Model | Provider | Monthly (Cached) | Cache Savings |', '|---|---|---:|---:|', ...lastRes.rows.slice(0, 10).map(m => `| ${{m.name}} | ${{m.provider}} | ${{fUsd(m.monthlyUsd)}} | -${{m.cacheSavingsPct}}% |`)].join('\\n');
          navigator.clipboard?.writeText(md);
        }});

        renderMain();
        renderAgent();
      }});
      </script>
    """
    ld = [{
        "@context": "https://schema.org", "@type": "WebApplication",
        "name": "AgentCost 2027 — Mistral 5, GPT-6.3, Claude 5.5 & Gemini 4 API Pricing Calculator",
        "url": f"{BASE}/", "applicationCategory": "DeveloperApplication", "operatingSystem": "Web",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    }]
    write_page("index.html", layout(
        "Mistral 5, GPT-6.3, Claude 5.5 & Gemini 4 API Pricing Calculator (Dec 2026)",
        "Free December 2026 LLM API & Prompt Caching cost calculator covering Mistral 5 Nano/Flash (1M context), GPT-6.3 Astra, Claude Opus/Sonnet 5.5, Gemini 4 Carbon, DeepSeek V4.1 Off-Peak & multi-turn agent loops.",
        "/", "home", body, ld=ld
    ))


def build_subpages() -> None:
    m5_body = """
      <span class="pill pill-new">Released Dec 2026 · Mistral 5 Nano (95B/7B) &amp; Mistral 5 Flash (422B/24B)</span>
      <h1>Mistral 5 Nano &amp; Flash API Pricing Calculator (1M Context + 88% Cache Discount)</h1>
      <p class="lead">Built with NVIDIA and the Nemotron Coalition, Mistral 5 Nano ($0.105/$0.30 per 1M) and Mistral 5 Flash ($0.21/$0.60 per 1M) deliver a 1-million-token multimodal context window with an aggressive 88% prompt cache read discount ($0.0125 / $0.025 per 1M).</p>
      <div class="bento">
        <section class="card span-7">
          <h2>Mistral 5 Official Pricing Matrix (Dec 2026)</h2>
          <table>
            <thead><tr><th>Model</th><th>Architecture</th><th>Input / 1M</th><th>Cached Input / 1M</th><th>Output / 1M</th><th>EU Residency</th></tr></thead>
            <tbody>
              <tr><td><strong>Mistral 5 Nano</strong></td><td>95B total / ~7B active MoE</td><td class="mono">$0.105</td><td class="mono" style="color:#34d399;">$0.0125 (-88%)</td><td class="mono">$0.30</td><td>+10%</td></tr>
              <tr><td><strong>Mistral 5 Flash</strong></td><td>422B total / ~24B active MoE</td><td class="mono">$0.210</td><td class="mono" style="color:#34d399;">$0.0250 (-88%)</td><td class="mono">$0.60</td><td>+10%</td></tr>
            </tbody>
          </table>
          <h3 style="margin-top:18px;">Why Mistral 5 Disrupts 2027 Agentic Workloads</h3>
          <p style="color:var(--muted);font-size:14px;">Compared to Claude Sonnet 5.5 ($2.00/$10.00) and GPT-6.2 Sol ($2.00/$10.00), Mistral 5 Flash cuts uncached input by <strong>89.5%</strong> and output tokens by <strong>94%</strong>, while supporting native 1M-token image+text windows ideal for document pipelines and background coding loops.</p>
          <p><a class="btn btn-primary" href="/">Run Full 18-Model Side-by-Side Comparison →</a></p>
        </section>
        <aside class="card span-5 prose">
          <h2>EU Data Residency (+10%) Check</h2>
          <p>Enterprise teams routing Mistral 5 through EU-hosted endpoints for GDPR residency pay a 10% regional variance ($0.1155 / $0.33 for Nano; $0.231 / $0.66 for Flash)—still roughly 10x cheaper than US flagship reasoning tiers.</p>
          <p>Toggle <strong>Mistral EU Data Residency (+10%)</strong> on our main calculator to inspect exact monthly budgets.</p>
        </aside>
      </div>
    """
    write_page("mistral-5-pricing/index.html", layout(
        "Mistral 5 Nano & Flash API Pricing Calculator (Dec 2026 — 1M Context & Cache)",
        "Exact Mistral 5 Nano ($0.105/$0.30) and Mistral 5 Flash ($0.21/$0.60) API pricing breakdown, 88% prompt cache discount, +10% EU residency variance, and vs. GPT-6 / Claude 5.5 / DeepSeek V4.1 comparison.",
        "/mistral-5-pricing/", "m5", m5_body, load_js=False
    ))

    ds_body = """
      <span class="pill">DeepSeek V4.1 Flash &amp; V4 Pro · Automatic 50% Off-Peak Discount</span>
      <h1>DeepSeek V4.1 Flash &amp; V4 Pro Peak vs. Off-Peak Pricing Guide</h1>
      <p class="lead">DeepSeek slashes API rates by 50% during Off-Peak windows (all weekend hours plus weekdays outside 01:00–04:00 UTC and 06:00–10:00 UTC), dropping DeepSeek V4.1 Flash to $0.15 input / $0.60 output and an astonishing $0.006/1M cache reads.</p>
      <div class="card prose">
        <h2>Official December 2026 DeepSeek Rate Table</h2>
        <table>
          <thead><tr><th>Model</th><th>Peak Input</th><th>Off-Peak Input (-50%)</th><th>Cache Read</th><th>Peak Output</th><th>Off-Peak Output (-50%)</th></tr></thead>
          <tbody>
            <tr><td><strong>DeepSeek V4 Pro</strong></td><td class="mono">$1.32</td><td class="mono" style="color:#34d399;">$0.66</td><td class="mono">$0.044</td><td class="mono">$3.96</td><td class="mono" style="color:#34d399;">$1.98</td></tr>
            <tr><td><strong>DeepSeek V4.1 Flash</strong></td><td class="mono">$0.30</td><td class="mono" style="color:#34d399;">$0.15</td><td class="mono" style="color:#34d399;">$0.006</td><td class="mono">$1.20</td><td class="mono" style="color:#34d399;">$0.60</td></tr>
          </tbody>
        </table>
        <h3>Best Practice for Batch &amp; Nightly Cron Pipelines</h3>
        <p>Schedule non-interactive evaluation sweeps, codebase indexing, and synthetic data generation outside 01:00–04:00 UTC and 06:00–10:00 UTC on weekdays (or on weekends) to cut DeepSeek V4 bills exactly in half with zero model quality loss.</p>
        <p><a class="btn btn-primary" href="/">Simulate DeepSeek Off-Peak vs. Mistral 5 Flash →</a></p>
      </div>
    """
    write_page("deepseek-v4-off-peak/index.html", layout(
        "DeepSeek V4.1 Flash & V4 Pro Peak vs. Off-Peak 50% Discount Calculator (Dec 2026)",
        "DeepSeek V4.1 Flash ($0.15 off-peak / $0.006 cache) and V4 Pro ($0.66 off-peak) exact UTC schedule and cost comparison against Mistral 5 and Qwen4.",
        "/deepseek-v4-off-peak/", "ds", ds_body, load_js=False
    ))

    vs_body = """
      <span class="pill">Frontier Flagships · Dec 2026 Pricing Matrix</span>
      <h1>GPT-6.3 Astra vs. Claude Opus 5.5 vs. Gemini 4 Carbon API Pricing</h1>
      <p class="lead">Flagship persistent reasoning models cost 15x–80x more per token than MoE workhorses like Mistral 5 Flash or GPT-6 Luna. Here is the exact December 2026 cost-routing guide for engineering teams.</p>
      <div class="card prose">
        <table>
          <thead><tr><th>Flagship Model</th><th>Input / 1M</th><th>Cached Input / 1M</th><th>Output / 1M</th><th>Best Production Role</th></tr></thead>
          <tbody>
            <tr><td><strong>GPT-6.3 Astra</strong></td><td class="mono">$8.00</td><td class="mono">$0.40</td><td class="mono">$40.00</td><td>24-hour persistent autonomous workflows</td></tr>
            <tr><td><strong>Claude Fable 5.2</strong></td><td class="mono">$8.00</td><td class="mono">$0.20</td><td class="mono">$40.00</td><td>Long-form architecture &amp; complex synthesis</td></tr>
            <tr><td><strong>Claude Opus 5.5</strong></td><td class="mono">$4.00</td><td class="mono">$0.20</td><td class="mono">$20.00</td><td>Deep code review &amp; multi-file reasoning</td></tr>
            <tr><td><strong>Gemini 4 Carbon</strong></td><td class="mono">$4.00</td><td class="mono">$0.20</td><td class="mono">$20.00</td><td>2M-token multimodal &amp; coding swarms</td></tr>
            <tr><td><strong>Claude Sonnet 5.5 / GPT-6.2 Sol</strong></td><td class="mono">$2.00</td><td class="mono">$0.10</td><td class="mono">$10.00</td><td>Daily interactive IDE coding agents</td></tr>
          </tbody>
        </table>
        <h3>The 90/10 Model-Routing Rule That Cuts Bills by 78%</h3>
        <p>Use frontier flagships (GPT-6.3 Astra, Claude Opus 5.5, or Gemini 4 Carbon) strictly for planning, final verification, and ambiguous escalations (~10% of calls), while routing deterministic extraction, formatting, and sub-agent tool loops (~90% of calls) to Mistral 5 Flash ($0.21/$0.60), DeepSeek V4.1 Flash, or GPT-6 Luna ($0.10/$0.50).</p>
        <p><a class="btn btn-primary" href="/">Model Your Exact Workload in the Calculator →</a></p>
      </div>
    """
    write_page("gpt-6-3-vs-claude-5-5-vs-gemini-4/index.html", layout(
        "GPT-6.3 Astra vs. Claude Opus 5.5 vs. Gemini 4 Carbon Pricing Comparison (Dec 2026)",
        "Side-by-side December 2026 API pricing for GPT-6.3 Astra ($8/$40), Claude Opus 5.5 ($4/$20), Gemini 4 Carbon ($4/$20), and Claude Sonnet 5.5 ($2/$10).",
        "/gpt-6-3-vs-claude-5-5-vs-gemini-4/", "vs", vs_body, load_js=False
    ))

    guide_body = """
      <span class="pill">Engineering Economics · Avoiding Quadratic Token Burn</span>
      <h1>The Agentic Loop Cost Guide: Why 25-Turn Agents Cost 12x More Than Single Prompts</h1>
      <p class="lead">In 2026, most runaway AI bills don't come from output tokens—they come from uncached multi-turn context snowballs inside autonomous coding and research loops.</p>
      <article class="card prose">
        <h2>1. The Quadratic Context Snowball Formula</h2>
        <p>Suppose your coding agent starts with a 15,000-token system prompt + codebase map and appends 2,500 tokens of tool output on each turn across 25 turns. Turn 1 sends 15K input tokens; Turn 25 sends 75K input tokens. Summed across all 25 turns, a single task consumes <strong>1,155,000 input tokens</strong>—over 1.1 million tokens for one ticket!</p>
        <h2>2. Why Prompt Caching Changes Everything (88%–95% Reduction)</h2>
        <p>When your prefix stays append-only and deterministic (no dynamic timestamps inside the system prompt, no re-ordering tool definitions between turns), turns 2 through 25 read almost the entire prior context from prompt cache. On <strong>Mistral 5 Flash</strong> ($0.025/1M cached) or <strong>Claude Sonnet 5.5</strong> ($0.10/1M cached), a 25-turn run drops by <strong>75%–88%</strong> immediately.</p>
        <h2>3. Four Engineering Fixes You Can Deploy Today</h2>
        <ul>
          <li><strong>Freeze Your Static Prefix:</strong> Put volatile data (current clock time, turn counters) at the very end of the user turn—never at the top of the system prompt—so cache hit rate stays above 85%.</li>
          <li><strong>Truncate Raw Logs Before Returning Tool Output:</strong> Pipe test runners and directory scans through `head`/`tail`/`grep` so 50KB of stack traces never enter the rolling conversation history.</li>
          <li><strong>Compact Context Every 20–30 Turns:</strong> Replace raw intermediate tool outputs with a concise structured state summary before context grows past 60K tokens.</li>
          <li><strong>Split Planner vs. Worker Models:</strong> Run your architect step on Opus 5.5 / Gemini 4 Carbon and execute repetitive edits/checks on Mistral 5 Nano/Flash or DeepSeek V4.1 Flash.</li>
        </ul>
      </article>
    """
    write_page("agent-loop-cost-guide/index.html", layout(
        "Agentic Loop Cost Guide — Stop Quadratic Multi-Turn LLM Token Burn (2026–2027)",
        "Learn why 25-turn autonomous AI agents burn 1M+ tokens per run and how append-only prompt caching + model routing cut API bills by 75%–88%.",
        "/agent-loop-cost-guide/", "guide", guide_body, load_js=False
    ))

    about_body = """
      <h1>About AgentCost 2027</h1>
      <article class="card prose">
        <p><strong>AgentCost 2027</strong> is an independent developer utility tracking verified public LLM API pricing, prompt caching discounts, regional residency surcharges, and multi-turn agentic loop economics across OpenAI, Anthropic, Google, Mistral, DeepSeek, and Alibaba Qwen.</p>
        <p>All calculations run 100% locally in your browser with zero login and zero telemetry. Source code and unit tests are open on <a href="https://github.com/287523023qq-hue/llm-cost-2027" target="_blank" rel="noopener">GitHub</a>.</p>
      </article>
    """
    write_page("about/index.html", layout("About — AgentCost 2027", "About AgentCost 2027 LLM API pricing methodology.", "/about/", "", about_body, load_js=False))

    contact_body = """
      <h1>Contact AgentCost 2027</h1>
      <article class="card prose">
        <p>Spotted a provider price update or want a new open-weight model added?</p>
        <ul>
          <li><strong>Email:</strong> <code>qq287523023@icloud.com</code></li>
          <li><strong>GitHub Issues:</strong> <a href="https://github.com/287523023qq-hue/llm-cost-2027/issues" target="_blank" rel="noopener">287523023qq-hue/llm-cost-2027</a></li>
        </ul>
      </article>
    """
    write_page("contact/index.html", layout("Contact — AgentCost 2027", "Contact AgentCost 2027 for LLM pricing updates.", "/contact/", "", contact_body, load_js=False))

    privacy_body = """
      <h1>Privacy Policy</h1>
      <p class="lead">Effective Date: December 18, 2026</p>
      <article class="card prose">
        <h2>1. Client-Side Calculation</h2>
        <p>Token volumes, request counts, and agent loop parameters entered into AgentCost 2027 are computed strictly inside your browser and are never transmitted to or stored on our servers.</p>
        <h2>2. Third-Party Advertising &amp; Google AdSense Disclosure</h2>
        <p>This website may display advertisements from third-party vendors, including <strong>Google AdSense</strong>. Third-party vendors, including Google, use cookies, web beacons, IP addresses, and similar browser identifiers to serve ads based on your prior visits to this site or other websites.</p>
        <ul>
          <li>You may opt out of personalized advertising at <a href="https://adssettings.google.com/" target="_blank" rel="noopener">Google Ads Settings</a> or <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener">www.aboutads.info</a>.</li>
          <li>Learn how Google handles partner site data at <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener">Google Partner Sites Policy</a>.</li>
        </ul>
        <h2>3. Contact</h2>
        <p>Questions regarding privacy may be directed to <code>qq287523023@icloud.com</code>.</p>
      </article>
    """
    write_page("privacy/index.html", layout("Privacy Policy — AgentCost 2027", "Privacy Policy and Google AdSense disclosures for AgentCost 2027.", "/privacy/", "", privacy_body, load_js=False))


def build_seo() -> None:
    (PUBLIC / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY + "\n", encoding="utf-8")
    (PUBLIC / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    slugs = ["/", "/mistral-5-pricing/", "/deepseek-v4-off-peak/", "/gpt-6-3-vs-claude-5-5-vs-gemini-4/", "/agent-loop-cost-guide/", "/about/", "/contact/", "/privacy/"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for s in slugs:
        pr = "1.0" if s in ("/", "/mistral-5-pricing/", "/deepseek-v4-off-peak/") else "0.7"
        sm.append(f"  <url><loc>{BASE}{s}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>")
    sm.append("</urlset>\n")
    (PUBLIC / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
    (PUBLIC / "llms.txt").write_text(
        f"# AgentCost 2027\n\nVerified December 2026 LLM API pricing & multi-turn Agentic Loop calculator.\n"
        f"- Main 18-Model Calculator: {BASE}/\n"
        f"- Mistral 5 Nano & Flash Pricing: {BASE}/mistral-5-pricing/\n"
        f"- DeepSeek V4.1 Off-Peak Guide: {BASE}/deepseek-v4-off-peak/\n"
        f"- GPT-6.3 vs Claude 5.5 vs Gemini 4: {BASE}/gpt-6-3-vs-claude-5-5-vs-gemini-4/\n"
        f"- Agent Loop Cost Guide: {BASE}/agent-loop-cost-guide/\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    build_home()
    build_subpages()
    build_seo()
    print("BUILD_LLM_COST_2027_OK")

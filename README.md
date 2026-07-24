# AI Agent Orchestrator

A small multi-agent AI system built on the Claude API: a chief "orchestrator" agent plans, delegates to specialist agents, then reviews and corrects their output before it reaches the user.

## How it works

```
User task
   │
   ▼
Pascal (orchestrator) — plans & delegates
   │
   ▼
Specialist agent executes (SQL/finance, docs/Q&A, translation, workflow automation, agent-platform ops)
   │
   ▼
Pascal — reviews output against a checklist, fixes issues directly
   │
   ▼
Final, corrected response
```

- **`agents.py`** — the orchestration core. One agent (Pascal) plans a task, routes it to the right specialist, then reviews the specialist's raw output before returning it — catching logic errors, missing edge cases, or hallucinated syntax before they reach the user.
- **`agent_dashboard.html`** — a self-contained, single-file visual dashboard for watching the agent team work: live status per agent, a running activity ticker, and a scripted demo sequence. Built on top of the visual language from [pixel-agents](https://github.com/pixel-agents-hq/pixel-agents) (MIT license, © Pablo De Lucca) — the pixel-office concept is his; this dashboard is a from-scratch HTML/CSS/JS reimplementation styled after it for a different use case (ops monitoring vs. VS Code agent viewing).

## Specialist agents

| Agent | Model tier | Handles |
|---|---|---|
| Pascal | top-tier, with fallback | Orchestration: plan, delegate, review |
| Marvel | high-capability | Complex SQL, financial reconciliation |
| Shiro | mid-tier | Documents, reports, debugging, Q&A |
| Jarvics | fast/cheap | Routing, translation, classification |
| n8n_every_day | mid-tier | Workflow automation design & debugging |
| Smart_Kun + Smart_Jang | mid-tier + fast | Agent-platform specialist, paired with an automatic QA reviewer |

## Why a review layer

Routing a task to the "right" specialist isn't enough — a specialist model can still produce code that doesn't run, miss an edge case, or violate a business rule it wasn't explicitly reminded of. Pascal's second pass exists specifically to catch that class of error before it reaches the user, and to say so explicitly (`— Pascal ✅` clean, or `— Pascal 🔧 [what changed]`) rather than silently passing bad output through.

## Setup

```bash
pip install anthropic
export ANTHROPIC_API_KEY=your-key-here
python agents.py
```

## License

MIT for the code in this repo. `agent_dashboard.html` is a visual reimplementation inspired by [pixel-agents](https://github.com/pixel-agents-hq/pixel-agents) (MIT, © Pablo De Lucca) — see attribution above.

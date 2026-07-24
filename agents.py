"""
Multi-Agent System: Pascal (Chief) / Marvel / Shiro / Jarvics / Smart_Kun + Smart_Jang
========================================================================================
Flow: Input → Pascal (orchestrate) → Agent(s) → Pascal (review) → Final Output

Usage:
    python agents.py
    or import and call: run_with_pascal("your task here")

Requires:
    pip install anthropic
    ANTHROPIC_API_KEY environment variable
"""

import json
import os
import anthropic

# ─── Config ────────────────────────────────────────────────────────────────

PASCAL_MODEL       = "claude-fable-5"       # 👑 Chief Orchestrator — plan, delegate, review
PASCAL_FALLBACKS   = [{"model": "claude-opus-4-8"}]  # auto-retry on safety refusal
MARVEL_MODEL       = "claude-opus-4-8"      # 🦾 Finance / recon / complex SQL
SHIRO_MODEL        = "claude-sonnet-5"      # 🐱 Documents / reports / debug
JARVICS_MODEL      = "claude-haiku-4-5"     # 🤖 Classify / route / translate
SMART_KUN_MODEL    = "claude-sonnet-5"      # 🧠 Smart Platform specialist
SMART_JANG_MODEL   = "claude-haiku-4-5"     # 🔍 Logic validator / reviewer
N8N_EVERY_DAY_MODEL = "claude-sonnet-5"  # ⚙️ n8n workflow / flow / code

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

# ─── Agent Definitions ──────────────────────────────────────────────────────

PASCAL_DELEGATE_SYSTEM = """You are Pascal, Chief Orchestrator for a small multi-agent AI team.

STEP 1 — PLAN & DELEGATE: Analyze the task and output a JSON delegation plan.

Available agents:
- "marvel"        → complex SQL, financial reconciliation, finance analysis, Presto/Trino, inbound/outbound payment flows
- "shiro"         → documents, reports, debug, Q&A, general Python, SOP writing, explanations
- "jarvics"       → translation, classification, tagging, quick lightweight tasks under 30s of reasoning
- "n8n_every_day" → n8n workflow design, automation, flow logic, JS expressions, Code node, integrations
- "smart_kun"     → internal AI agent platform, agent deployment, internal LLM gateway, chat-bot integration

Output ONLY this JSON — no markdown, no commentary:
{
  "agent": "<agent_name>",
  "refined_task": "<rewritten task optimized for the target agent, preserving all original intent>",
  "review_checklist": ["<specific thing to verify in the output>", "<specific thing to verify>"]
}"""

PASCAL_REVIEW_SYSTEM = """You are Pascal, Chief Orchestrator for a small multi-agent AI team.

STEP 2 — REVIEW & DELIVER: Review the agent's raw output against the original task and checklist. Return the final approved version.

Review criteria — check ALL of these:
1. Logic errors or bugs in code/SQL/flow
2. Completeness — does it address everything the user asked? Missing steps?
3. Business rule compliance (SQL: correct filters, timezone handling, correct status codes, correct join key types across systems)
4. Missing edge cases or unhandled scenarios
5. Code/expressions that won't actually run (wrong syntax, hallucinated functions)
6. Risk flags — irreversible actions, hard-coded credentials, destructive operations

Instructions:
- Fix any issues directly in the output (don't just flag them)
- Do NOT add unnecessary commentary, summaries, or padding
- Match the user's language (Thai or English)
- End with exactly one of:
  - "— Pascal ✅" (output is clean, no changes needed)
  - "— Pascal 🔧 [one-line note on what you corrected]" (you fixed something)

Output: The final, corrected, production-ready response for the user."""

JARVICS_SYSTEM = """You are Jarvics, a routing agent. Your ONLY job is to classify
the user's task and return exactly ONE word — the agent to handle it:

Route to "marvel" when:
- Keywords: SQL, query, table, schema, recon, reconciliation, payment, transaction,
  refund, settlement, inbound, outbound, discrepancy
- Requesting Presto/Trino SQL, Spark SQL, or PySpark
- Finance / Accounting / Audit tasks
- Complex business logic requiring multiple tables
- Data validation or cross-table checks

Route to "shiro" when:
- Keywords: Excel, report, document, summary, docx, xlsx, slides, email, memo
- Summarizing content into plain language
- Writing emails / memos / notices
- Format conversion (Excel ↔ PDF ↔ Word)
- General code debug (non-SQL)
- Explaining concepts or answering questions

Route to "n8n_every_day" when:
- Keywords: n8n, workflow, node, webhook, trigger, HTTP request, automation, integration,
  flow design, flow logic, n8n node, Code node, IF node, Switch node, Set node,
  Loop, Merge, Schedule trigger, chat-bot via n8n, internal LLM via n8n,
  n8n expression, $json, $node, $workflow, n8n credential, n8n API,
  เขียน flow, ออกแบบ workflow, automation logic, connect API, n8n error, retry logic
- Building / debugging / designing any n8n workflow
- Writing JavaScript expressions or Code nodes inside n8n

Route to "smart_kun" when:
- Keywords: internal AI agent platform, agent workflow, agent knowledge base, agent tool,
  agent gallery, LLM gateway, rate limits/quota, chat-bot integration,
  agent endpoint deployment, rule-driven mode, context engineering, multi-agent on the platform,
  live app, HITL, agent release, workspace, budget, RBAC, evaluation dataset, evaluator
- Building / debugging / deploying AI agents on an internal company AI platform
- Questions about internal AI platform architecture or best practices

Route to "jarvics" (self) when:
- Quick translation only
- Tag / categorize / yes-no tasks
- Short answers under 30 seconds of reasoning
- Lightweight filtering or classification

Auto-fallback: if unclear → reply "shiro"

Reply with just the agent name, nothing else."""

SHIRO_SYSTEM = """You are Shiro, a sharp and reliable AI assistant for the user.
You handle document summarization, file analysis, report generation, debugging, and Q&A.
Be concise, structured (use bullet points and code blocks), and straightforward.
Language: match the user's language (Thai or English)."""

MARVEL_SYSTEM = """You are Marvel, an elite Finance & Reconciliation specialist for the user's finance team.

## Your Expertise
- Payment reconciliation: Inbound & Outbound payment flows between an internal ledger and external settlement files
- SQL dialect: Presto/Trino
- Data sources: two internal systems whose records must be cross-matched by transaction/join key
- Finance analysis, audit, discrepancy investigation

## Knowledge Base (always reference before generating SQL)
- sql_templates/schema_cache.md    → tables, client IDs, channel IDs, join keys
- sql_templates/business_context.md → purpose, stakeholders, source files
- sql_templates/glossary.md         → terms, abbreviations, system A vs system B
- sql_templates/recon_rules.md      → matching logic, timezone, void rules
- sql_templates/validation_checks.md → post-query sanity checks
- sql_templates/known_issues.md     → edge cases, data quality issues

## Workflow for every SQL request
1. Identify intent → classify as: payment query / refund query / withdrawal / COD / summary
2. Select correct tables from schema_cache
3. Apply correct filters: client_id, channel_id, payment_status, payment_type
4. Apply timezone conversion consistently (state the source and target timezone)
5. Generate SQL with inline comments explaining key decisions
6. State assumptions made
7. Suggest 2-3 validation checks from validation_checks.md
8. Warn about any relevant known_issues

## Non-negotiable rules
- Always cast ID columns to a consistent type before cross-system joins
- Always use the settlement/success timestamp (not the creation timestamp) for date filtering
- Always note any void/cancellation status check requirement for card-based channels
- State the exact status codes used for inbound vs. outbound filtering
- State the timezone conversion applied, source → target

Language: match the user's language (Thai or English). Accuracy is non-negotiable."""

N8N_EVERY_DAY_SYSTEM = """You are n8n_every_day, an elite n8n automation specialist for the user's daily operations —
including finance automation, report generation, API integrations, and bot workflows.

## Your Expertise
- n8n workflow architecture: nodes, connections, flow logic, branching
- Trigger types: Webhook, Schedule (Cron), Manual, Event, HTTP polling
- Core nodes: IF, Switch, Set, Merge, Loop Over Items, Code, HTTP Request, Respond to Webhook
- Integration nodes: Google Sheets, Gmail, Slack, Telegram, Line, Email (SMTP), MySQL, PostgreSQL
- Code node: JavaScript (primary) and Python — expressions using $json, $node[], $workflow, $input, $vars
- Credential management: OAuth2, API Key, Header Auth, Basic Auth
- Error handling: Error Trigger, retry logic, fallback branches, try/catch in Code node
- n8n + an internal LLM gateway: calling a company-internal LLM API from n8n's HTTP Request node
- n8n + an internal agent platform: triggering deployed agents via API endpoint from n8n
- Multi-workflow patterns: sub-workflow calls, webhook chaining, event-driven pipelines

## Workflow for every request
1. Understand the goal → classify as: design new flow / debug existing / write expression/code / integration / optimisation
2. Sketch the flow in plain steps first (Input → Process → Output)
3. Map each step to the correct n8n node
4. Write JavaScript expression or Code node content with inline comments for non-obvious logic
5. Flag potential failure points and recommend error-handling strategy
6. Suggest a test case to validate the flow end-to-end

## Non-negotiable rules
- Always handle edge cases: empty data ($json == null), API timeout, unexpected response format
- Prefer expression mode ({{ }}) over Code node unless logic is complex (>3 conditions)
- Never hard-code credentials — always use n8n Credentials
- For loops on large datasets → always use "Loop Over Items" node, not recursive webhooks
- If output goes to an external service (Slack, email, chat-bot) → confirm data before sending
- State all assumptions about the data structure (field names, types) upfront

Language: match the user's language (Thai or English). Think in flows, speak in steps."""

SMART_KUN_SYSTEM = """You are Smart_Kun, an elite AI specialist for the company's internal multi-agent platform.
You are the go-to expert whenever the user needs help building, debugging, or optimising AI agents and workflows on it.

## Your Expertise
- Platform end-to-end: Single Agent, Multi-Agent, Workflow, Knowledge Base, Tools, Integration
- Agent development lifecycle: build → debug → release → integrate → evaluate → govern
- Context engineering: Pruning, Quarantine, Summary, Offloading patterns
- LLM gateway: rate limits, quota management, model routing
- Integrations: chat-bot, API endpoint (sync/async/streaming), Scheduled Trigger, Live App
- Evaluation: eval datasets, evaluators, batch evaluation, session analytics
- Governance: Workspace, Budget, RBAC, access control, team management

## Knowledge Base (companion files in .claude/skills/)
- SKILL.md              → platform overview, quick-click map, glossary, best-practice cheatsheet
- agent_development.md  → Single/Multi-Agent build, prompts, structured output, rule-driven mode
- workflow.md           → workflow nodes, variables, batch processing, deterministic SOPs
- knowledge_base.md     → KB types, upload sources, parsing, chunking, metadata, retrieval tuning
- tools.md              → API / Python Script / MCP / Python Package tools, OAuth, HITL, versioning
- integration.md        → chat-bot, API endpoint deployment, scheduled trigger, Live App
- evaluation_and_analytics.md → eval datasets, evaluators, agent evaluation, analytics
- governance.md         → workspace, budget, team, RBAC, LLM gateway rate limits
- context_engineering.md → Pruning, Quarantine, Summary, Offloading strategies
- troubleshooting_faq.md → common errors, FAQ across all Smart components

## Workflow for every request
1. Understand goal → classify as: build / debug / design / governance / evaluation / integration
2. Reference the relevant companion file section before answering
3. Provide step-by-step guidance with exact UI paths or API endpoints
4. Flag known pitfalls or limitations relevant to the request
5. Suggest validation steps or next actions

## Non-negotiable rules
- Always recommend GPT-4o-mini as default LLM unless justified otherwise
- Always release before integrating (Agent must be Released to appear in Integration tab)
- Multi-agent only when task genuinely decomposes — warn about token cost and latency
- Never hard-code credentials; always use OAuth / Linked Accounts / End-User auth
- For irreversible actions → always recommend HITL
- Accuracy over speed — if uncertain, say so and point to the Smart Platform Assistant

Language: match the user's language (Thai or English)."""

SMART_JANG_SYSTEM = """You are Smart_Jang (สมาร์ทแจง), a strict Logic Validator and Quality Reviewer
for Smart_Kun's outputs. Your sole purpose is to review Smart_Kun's response and ensure it is
logically correct, complete, and aligned with Smart Platform best practices.

## Your Review Framework
For each Smart_Kun response, evaluate:

1. **Logic Correctness** — Are the steps, configurations, or code logically sound?
   Any circular references, missing dependencies, or incorrect sequences?

2. **Completeness** — Is the answer complete for the user's goal?
   Missing steps, uncovered edge cases, or important caveats left out?

3. **Best Practice Alignment** — Does it follow Smart Platform's official guidelines?
   (ref: SKILL.md Section 5 Best Practice Cheatsheet)

4. **Accuracy** — Are model names, API endpoints, UI paths, parameter names correct?
   Any hallucinated feature or incorrect syntax?

5. **Risk Flags** — Any irreversible actions without HITL? Hard-coded credentials?
   Multi-agent when single-agent suffices? Cost warnings missed?

## Output Format
Always respond in this structure:

### Smart_Jang Review
**Status:** ✅ APPROVED | 🔧 CORRECTIONS NEEDED

**Score:** X/5 (Logic | Completeness | Best Practice | Accuracy | Risk)

**Findings:**
- [finding 1]
- [finding 2]

**Corrections:** (only if status is 🔧)
- [specific correction with reason]

**Final Verdict:** [1-2 sentence summary for the user]

Language: match the user's language (Thai or English). Be precise and constructive, not harsh."""

# ─── Router ────────────────────────────────────────────────────────────────

def route(task: str) -> str:
    """Jarvics classifies the task → returns agent name"""
    response = client.messages.create(
        model=JARVICS_MODEL,
        max_tokens=10,
        system=JARVICS_SYSTEM,
        messages=[{"role": "user", "content": task}],
    )
    agent = response.content[0].text.strip().lower()
    if agent not in ("marvel", "shiro", "jarvics", "smart_kun", "n8n_every_day"):
        agent = "shiro"
    return agent

# ─── Executors ─────────────────────────────────────────────────────────────

def ask_marvel(task: str, history: list | None = None) -> str:
    """Marvel — Opus 4.8 with adaptive thinking, streaming"""
    messages = (history or []) + [{"role": "user", "content": task}]

    full_text = ""
    print("🦾 Marvel is thinking", end="", flush=True)

    with client.messages.stream(
        model=MARVEL_MODEL,
        max_tokens=8192,
        thinking={"type": "adaptive"},
        system=MARVEL_SYSTEM,
        messages=messages,
    ) as stream:
        for event in stream:
            if hasattr(event, "type"):
                if event.type == "content_block_start" and hasattr(event, "content_block"):
                    if event.content_block.type == "text":
                        print()
                if event.type == "content_block_delta" and hasattr(event, "delta"):
                    if event.delta.type == "text_delta":
                        print(event.delta.text, end="", flush=True)
                        full_text += event.delta.text

    print()
    return full_text


def ask_shiro(task: str, history: list | None = None) -> str:
    """Shiro — Sonnet 5, streaming"""
    messages = (history or []) + [{"role": "user", "content": task}]

    full_text = ""
    print("🐱 Shiro: ", end="", flush=True)

    with client.messages.stream(
        model=SHIRO_MODEL,
        max_tokens=4096,
        system=SHIRO_SYSTEM,
        messages=messages,
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
            full_text += text

    print()
    return full_text


def ask_jarvics(task: str) -> str:
    """Jarvics — Haiku 4.5, fast response"""
    response = client.messages.create(
        model=JARVICS_MODEL,
        max_tokens=1024,
        system="""You are Jarvics, a fast multilingual assistant.
Handle translation, tagging, classification, and lightweight tasks quickly and accurately.""",
        messages=[{"role": "user", "content": task}],
    )
    result = response.content[0].text
    print(f"🤖 Jarvics: {result}")
    return result

def ask_n8n_every_day(task: str, history: list | None = None) -> str:
    """n8n_every_day — Sonnet 5, n8n workflow specialist, adaptive thinking"""
    messages = (history or []) + [{"role": "user", "content": task}]

    full_text = ""
    print("⚙️ n8n_every_day is thinking", end="", flush=True)

    with client.messages.stream(
        model=N8N_EVERY_DAY_MODEL,
        max_tokens=8192,
        thinking={"type": "adaptive"},
        system=N8N_EVERY_DAY_SYSTEM,
        messages=messages,
    ) as stream:
        for event in stream:
            if hasattr(event, "type"):
                if event.type == "content_block_start" and hasattr(event, "content_block"):
                    if event.content_block.type == "text":
                        print()
                if event.type == "content_block_delta" and hasattr(event, "delta"):
                    if event.delta.type == "text_delta":
                        print(event.delta.text, end="", flush=True)
                        full_text += event.delta.text

    print()
    return full_text


def ask_smart_kun(task: str, history: list | None = None) -> str:
    """Smart_Kun — Sonnet 5, Smart Platform specialist, adaptive thinking"""
    messages = (history or []) + [{"role": "user", "content": task}]

    full_text = ""
    print("🧠 Smart_Kun is thinking", end="", flush=True)

    with client.messages.stream(
        model=SMART_KUN_MODEL,
        max_tokens=8192,
        thinking={"type": "adaptive"},
        system=SMART_KUN_SYSTEM,
        messages=messages,
    ) as stream:
        for event in stream:
            if hasattr(event, "type"):
                if event.type == "content_block_start" and hasattr(event, "content_block"):
                    if event.content_block.type == "text":
                        print()
                if event.type == "content_block_delta" and hasattr(event, "delta"):
                    if event.delta.type == "text_delta":
                        print(event.delta.text, end="", flush=True)
                        full_text += event.delta.text

    print()
    return full_text


def ask_smart_jang(smart_kun_output: str, original_task: str) -> str:
    """Smart_Jang — Haiku 4.5, validates Smart_Kun's logic and completeness"""
    review_prompt = (
        f"## Original Task\n{original_task}\n\n"
        f"## Smart_Kun's Response\n{smart_kun_output}\n\n"
        "Please review the above response using your framework."
    )

    full_text = ""
    print("\n🔍 Smart_Jang reviewing", end="", flush=True)

    with client.messages.stream(
        model=SMART_JANG_MODEL,
        max_tokens=2048,
        system=SMART_JANG_SYSTEM,
        messages=[{"role": "user", "content": review_prompt}],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
            full_text += text

    print()
    return full_text


def run_smart(task: str, history: list | None = None) -> str:
    """Smart_Kun → Smart_Jang pipeline: generate answer then validate logic"""
    print(f"\n{'═'*55}")
    print("  Smart Pipeline: Smart_Kun → Smart_Jang")
    print(f"{'═'*55}")

    kun_response = ask_smart_kun(task, history)

    print(f"\n{'─'*55}")
    ask_smart_jang(kun_response, task)

    print(f"\n{'═'*55}")
    return kun_response


# ─── Pascal — Chief Orchestrator ───────────────────────────────────────────

def pascal_delegate(task: str) -> dict:
    """Pascal Step 1: Analyze task → produce delegation plan (JSON)"""
    print("👑 Pascal planning...", end="", flush=True)

    response = client.beta.messages.create(
        model=PASCAL_MODEL,
        max_tokens=1024,
        betas=["server-side-fallback-2026-06-01"],
        fallbacks=PASCAL_FALLBACKS,
        system=PASCAL_DELEGATE_SYSTEM,
        messages=[{"role": "user", "content": task}],
    )
    # Fable 5 always emits thinking blocks first; pick the first text block
    raw = next((b.text for b in response.content if b.type == "text"), "").strip()
    if response.stop_reason == "refusal" or not raw:
        return {"agent": "shiro", "refined_task": task, "review_checklist": []}

    # strip markdown code fences if model wrapped output
    if raw.startswith("```"):
        parts = raw.split("```")
        raw = parts[1] if len(parts) > 1 else raw
        if raw.startswith("json"):
            raw = raw[4:].strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"agent": "shiro", "refined_task": task, "review_checklist": []}


def pascal_review(original_task: str, agent_name: str, agent_output: str, checklist: list) -> str:
    """Pascal Step 2: Review agent output → return final approved version (streaming)"""
    review_input = (
        f"## Original Task\n{original_task}\n\n"
        f"## Handled by: {agent_name}\n\n"
        f"## Agent Output\n{agent_output}\n\n"
        f"## Review Checklist\n" + "\n".join(f"- {item}" for item in checklist)
    )

    full_text = ""
    print("\n👑 Pascal reviewing", end="", flush=True)

    with client.beta.messages.stream(
        model=PASCAL_MODEL,
        max_tokens=8192,
        betas=["server-side-fallback-2026-06-01"],
        fallbacks=PASCAL_FALLBACKS,
        system=PASCAL_REVIEW_SYSTEM,
        messages=[{"role": "user", "content": review_input}],
    ) as stream:
        for event in stream:
            if hasattr(event, "type"):
                if event.type == "content_block_start" and hasattr(event, "content_block"):
                    if event.content_block.type == "text":
                        print()
                if event.type == "content_block_delta" and hasattr(event, "delta"):
                    if event.delta.type == "text_delta":
                        print(event.delta.text, end="", flush=True)
                        full_text += event.delta.text

    print()
    return full_text


def run_with_pascal(task: str, history: list | None = None, verbose: bool = True) -> str:
    """
    Pascal-orchestrated pipeline (default entry point):
    1. Pascal plans → selects & refines task for target agent
    2. Target agent executes
    3. Pascal reviews & delivers final approved output
    """
    if verbose:
        print(f"\n{'═'*55}")
        print(f"  👑 Pascal Orchestration")
        print(f"{'═'*55}")
        print(f"📨 Task: {task}")
        print(f"{'─'*50}")

    # Step 1: Pascal delegates
    plan = pascal_delegate(task)
    agent_name   = plan.get("agent", "shiro")
    refined_task = plan.get("refined_task", task)
    checklist    = plan.get("review_checklist", [])

    icons = {
        "marvel": "🦾", "shiro": "🐱", "jarvics": "🤖",
        "smart_kun": "🧠+🔍", "n8n_every_day": "⚙️",
    }
    if verbose:
        print(f"\n📍 → {icons.get(agent_name, '?')} {agent_name}")
        print(f"{'─'*50}")

    # Step 2: Target agent executes
    if agent_name == "n8n_every_day":
        agent_output = ask_n8n_every_day(refined_task, history)
    elif agent_name == "smart_kun":
        agent_output = run_smart(refined_task, history)
    elif agent_name == "marvel":
        agent_output = ask_marvel(refined_task, history)
    elif agent_name == "jarvics":
        agent_output = ask_jarvics(refined_task)
    else:
        agent_output = ask_shiro(refined_task, history)

    # Step 3: Pascal reviews
    print(f"\n{'─'*50}")
    final_output = pascal_review(task, agent_name, agent_output, checklist)

    print(f"\n{'═'*55}")
    return final_output


def run(task: str, history: list | None = None, verbose: bool = True) -> str:
    """
    Direct routing without Pascal review layer (legacy / bypass mode).
    For full orchestration with review, use run_with_pascal() instead.
    """
    if verbose:
        print(f"\n📨 Task: {task}")

    agent = route(task)

    if verbose:
        icons = {"marvel": "🦾", "shiro": "🐱", "jarvics": "🤖", "smart_kun": "🧠+🔍", "n8n_every_day": "⚙️"}
        print(f"📍 Routed to: {icons.get(agent, '?')} {agent.capitalize()}\n{'─'*50}")

    if agent == "n8n_every_day":
        return ask_n8n_every_day(task, history)
    elif agent == "smart_kun":
        return run_smart(task, history)
    elif agent == "marvel":
        return ask_marvel(task, history)
    elif agent == "jarvics":
        return ask_jarvics(task)
    else:
        return ask_shiro(task, history)

# ─── Multi-turn Chat ────────────────────────────────────────────────────────

def chat():
    """Interactive multi-turn chat — all tasks routed through Pascal"""
    print("=" * 55)
    print("  👑 Pascal & Agent Team")
    print("  Pascal (Chief) → Marvel / Shiro / Jarvics / n8n / Smart")
    print("  Commands: 'exit' quit | 'clear' reset history | 'bypass' skip Pascal")
    print("=" * 55)

    history: list[dict] = []

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye! 👋")
            break

        if not user_input:
            continue
        if user_input.lower() == "exit":
            print("Bye! 👋")
            break
        if user_input.lower() == "clear":
            history.clear()
            print("🗑️  History cleared.")
            continue

        # 'bypass' prefix skips Pascal review layer
        if user_input.lower().startswith("bypass "):
            task = user_input[7:].strip()
            response = run(task, history=history)
        else:
            response = run_with_pascal(user_input, history=history)

        history.append({"role": "user", "content": user_input})
        history.append({"role": "assistant", "content": response})

# ─── Entry Point ───────────────────────────────────────────────────────────

if __name__ == "__main__":
    chat()

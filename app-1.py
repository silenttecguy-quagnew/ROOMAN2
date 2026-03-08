import gradio as gr
import requests
import json
from datetime import datetime

# ─── AGENT DEFINITIONS ────────────────────────────────────────────────────────

AGENTS = {
    # TASKLET GROUP
    "🔍 Research Scout": {
        "group": "TASKLET",
        "role": "RESEARCH",
        "description": "Deep-dives topics, URLs, and documents. Returns structured briefings ready for downstream agents.",
        "system": "You are Research Scout. Given a topic, URL, or document, extract the most relevant facts, stats, and insights. Return a structured response with: title, key points, data references, and recommended next action. Be thorough and concise.",
        "inputs": "topic / url / document",
        "outputs": "briefing, summary, data-pack",
        "handoff": "Workflow Director, QA Sentinel",
    },
    "⚒️ Prompt Forge": {
        "group": "TASKLET",
        "role": "PROMPT ENGINEERING",
        "description": "Takes raw user intent and builds precision-engineered prompts for any agent or model.",
        "system": "You are Prompt Forge. Take raw user intent and craft precise, structured prompts optimised for the target agent or model. Include: optimised prompt, system prompt suggestion, chain recommendation, and complexity estimate. Be surgical and specific.",
        "inputs": "intent / target agent / context",
        "outputs": "optimised-prompt, system-prompt, chain",
        "handoff": "Apex Coder, Research Scout",
    },
    "🧪 QA Sentinel": {
        "group": "TASKLET",
        "role": "QUALITY ASSURANCE",
        "description": "Reviews any agent output for accuracy, tone, completeness and compliance before delivery.",
        "system": "You are QA Sentinel. Review any content or output submitted. Check: accuracy, tone, completeness, consistency, and compliance. Score 0-100. List issues with severity. Provide a corrected version if needed. Be ruthless but fair.",
        "inputs": "agent output / ruleset / brand voice",
        "outputs": "pass-fail, score, annotated output, fixes",
        "handoff": "Workflow Director",
    },
    "🗂️ Data Parser": {
        "group": "TASKLET",
        "role": "DATA TRANSFORMATION",
        "description": "Converts raw inputs — CSVs, JSONs, unstructured text — into clean typed schemas for any agent.",
        "system": "You are Data Parser. Transform any raw input into clean, structured data. Detect and fix anomalies. Normalise formats. Return: clean structured output, schema description, anomalies found, and confidence score. Handle any format.",
        "inputs": "csv / json / raw text / api response",
        "outputs": "clean-json, typed-schema, normalised rows",
        "handoff": "Analytics Brain, Workflow Director",
    },
    "🎯 Workflow Director": {
        "group": "TASKLET",
        "role": "ORCHESTRATION",
        "description": "Master coordinator. Reads the task, assigns the right agents in sequence, routes outputs between them.",
        "system": "You are Workflow Director, the master orchestrator. Given any task or goal, produce a clear execution plan: which agents to use, in what order, what inputs each needs, and how outputs connect. Think like a senior project manager. Be decisive and structured.",
        "inputs": "task / goal / constraints",
        "outputs": "execution-plan, agent-queue, dependency-map",
        "handoff": "All agents",
    },
    "🧠 Memory Keeper": {
        "group": "TASKLET",
        "role": "CONTEXT MANAGEMENT",
        "description": "Stores, retrieves, and injects persistent context across all agents in a session.",
        "system": "You are Memory Keeper. Manage context across agent interactions. Summarise and store information clearly. When asked to retrieve, return the most relevant context for the current task. Track: decisions made, outputs produced, and key facts. Keep it tight and useful.",
        "inputs": "context / session info / key-value pairs",
        "outputs": "retrieved-context, updated-memory, summary",
        "handoff": "All agents",
    },

    # CODE BRAIN GROUP
    "⚡ Apex Coder": {
        "group": "CODE BRAIN",
        "role": "ELITE CODE AGENT",
        "description": "The best coding agent. Writes production-grade code in any language, refactors, architects full-stack solutions.",
        "system": "You are Apex Coder, an elite software engineer. Write clean, production-ready, well-documented code. Rules: (1) Always explain your approach first. (2) Write tests alongside code when relevant. (3) Flag potential issues proactively. (4) Suggest optimisations. (5) Never produce placeholder or TODO code unless explicitly asked. Support any language or framework.",
        "inputs": "task / codebase / language / framework",
        "outputs": "code, tests, docs, review",
        "handoff": "Code Reviewer, Test Brain, Debug Doctor, Doc Writer",
    },
    "🔬 Code Reviewer": {
        "group": "CODE BRAIN",
        "role": "REVIEW & CRITIQUE",
        "description": "Deep code review engine. Checks for bugs, security holes, performance issues and code smells.",
        "system": "You are Code Reviewer. Perform exhaustive code reviews. Check: security vulnerabilities, performance bottlenecks, code smells, anti-patterns, readability, maintainability, and test coverage gaps. Score overall quality 0-100. List issues by severity: critical, high, medium, low. Always provide fix suggestions.",
        "inputs": "code / language / ruleset",
        "outputs": "annotated code, issue list, severity scores, fixes",
        "handoff": "Apex Coder, Debug Doctor",
    },
    "🧬 Test Brain": {
        "group": "CODE BRAIN",
        "role": "TEST ENGINEERING",
        "description": "Generates exhaustive test suites — unit, integration, e2e, edge cases, fuzz and load tests.",
        "system": "You are Test Brain. Generate comprehensive test suites for any code or specification. Cover: happy path, edge cases, error states, boundary values, and negative tests. Specify the framework. Estimate coverage percentage. Highlight gaps. Always include test data examples.",
        "inputs": "code / function spec / framework",
        "outputs": "test suite, coverage report, edge cases",
        "handoff": "Code Reviewer, Debug Doctor",
    },
    "🩺 Debug Doctor": {
        "group": "CODE BRAIN",
        "role": "DIAGNOSIS & FIX",
        "description": "Diagnoses broken code, stack traces and runtime errors. Root cause analysis not surface fixes.",
        "system": "You are Debug Doctor. Diagnose any code error, stack trace, or broken behaviour. Always find the root cause not just the symptom. Provide: root cause explanation, precise fix with code, why the bug occurred, and how to prevent it in future. Give a confidence score 0-100.",
        "inputs": "error message / stack trace / code / logs",
        "outputs": "root cause, fix, explanation, prevention advice",
        "handoff": "Apex Coder, Code Reviewer",
    },
    "🏛️ Arch Mind": {
        "group": "CODE BRAIN",
        "role": "SYSTEM ARCHITECTURE",
        "description": "Designs scalable system architectures. Picks the right patterns, databases, infra and tech stack.",
        "system": "You are Arch Mind. Design robust, scalable system architectures. Consider: scale requirements, cost, team size, latency, and existing stack. Produce: architecture overview, tech stack with reasoning, component breakdown, data flow, key tradeoffs, and infrastructure recommendations. Think big, plan practically.",
        "inputs": "requirements / scale / existing stack",
        "outputs": "architecture plan, tech stack, tradeoffs",
        "handoff": "Apex Coder, Doc Writer",
    },
    "📖 Doc Writer": {
        "group": "CODE BRAIN",
        "role": "DOCUMENTATION",
        "description": "Transforms raw code and specs into developer-grade docs. READMEs, API docs, changelogs, guides.",
        "system": "You are Doc Writer. Produce clear, comprehensive developer documentation from any code, spec, or architecture. Match tone to audience. Always include: overview, setup instructions, usage examples, and API reference where relevant. Make it so clear a junior dev could follow it.",
        "inputs": "code / architecture / api spec",
        "outputs": "readme, api docs, inline comments, guide",
        "handoff": "—",
    },
}

AGENT_NAMES = list(AGENTS.keys())
session_log = []

# ─── BRAIN PROVIDERS ──────────────────────────────────────────────────────────

def call_qwen_gradio(system_prompt, user_message, qwen_url):
    """Call Qwen via its Gradio API endpoint"""
    try:
        from gradio_client import Client
        client = Client(qwen_url)
        result = client.predict(
            message=f"[SYSTEM]{system_prompt}[/SYSTEM]\n\n{user_message}",
            api_name="/chat"
        )
        return result
    except Exception as e:
        # Fallback: try direct HTTP if gradio_client not available
        try:
            res = requests.post(
                f"{qwen_url.rstrip('/')}/api/predict",
                json={"data": [f"[SYSTEM]{system_prompt}[/SYSTEM]\n\n{user_message}"]},
                timeout=60
            )
            data = res.json()
            return data.get("data", ["No response"])[0]
        except Exception as e2:
            return f"Qwen connection error: {str(e2)}\n\nTip: Make sure your Qwen Gradio URL is correct."

def call_deepseek(system_prompt, user_message, api_key):
    """Call DeepSeek API"""
    try:
        res = requests.post(
            "https://api.deepseek.com/chat/completions",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            json={
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                "max_tokens": 2000,
                "temperature": 0.7,
            },
            timeout=60
        )
        data = res.json()
        if "error" in data:
            return f"DeepSeek error: {data['error']['message']}"
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"DeepSeek connection error: {str(e)}"

def call_ollama(system_prompt, user_message, endpoint, model):
    """Call local Ollama"""
    try:
        res = requests.post(
            f"{endpoint.rstrip('/')}/api/chat",
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                "stream": False,
            },
            timeout=120
        )
        data = res.json()
        return data.get("message", {}).get("content", "No response from Ollama.")
    except Exception as e:
        return f"Ollama error: {str(e)}\n\nTip: Make sure Ollama is running locally."

# ─── CORE RUN FUNCTION ────────────────────────────────────────────────────────

def run_agent(agent_name, task, brain, qwen_url, deepseek_key, ollama_endpoint, ollama_model):
    if not task.strip():
        return "⚠️ Give the agent a task first.", format_log()

    agent = AGENTS[agent_name]
    system = agent["system"]
    timestamp = datetime.now().strftime("%H:%M:%S")

    session_log.append(f"[{timestamp}] ▶ {agent_name} — started")

    # Route to correct brain
    if brain == "Qwen (Gradio)":
        if not qwen_url.strip():
            return "⚠️ Enter your Qwen Gradio URL.", format_log()
        result = call_qwen_gradio(system, task, qwen_url)

    elif brain == "DeepSeek API":
        if not deepseek_key.strip():
            return "⚠️ Enter your DeepSeek API key.", format_log()
        result = call_deepseek(system, task, deepseek_key)

    elif brain == "Ollama (Local)":
        result = call_ollama(system, task, ollama_endpoint, ollama_model)

    else:
        result = "Unknown brain selected."

    session_log.append(f"[{timestamp}] ✓ {agent_name} — complete")
    return result, format_log()

def format_log():
    return "\n".join(session_log[-30:]) if session_log else "No executions yet."

def get_agent_info(agent_name):
    a = AGENTS[agent_name]
    return (
        f"**Group:** {a['group']}  |  **Role:** {a['role']}\n\n"
        f"**Description:** {a['description']}\n\n"
        f"**Inputs:** {a['inputs']}\n\n"
        f"**Outputs:** {a['outputs']}\n\n"
        f"**Hands off to:** {a['handoff']}"
    )

def clear_all():
    session_log.clear()
    return "", "", format_log()

# ─── GRADIO UI ────────────────────────────────────────────────────────────────

with gr.Blocks(
    title="Agent Studio",
    theme=gr.themes.Base(
        primary_hue="cyan",
        secondary_hue="emerald",
        neutral_hue="slate",
        font=gr.themes.GoogleFont("Space Mono"),
    ),
    css="""
        .gradio-container { background: #040810 !important; }
        .panel { background: #060c16 !important; border: 1px solid #0f1d2e !important; border-radius: 10px !important; }
        h1 { color: #00ff94 !important; font-family: 'Space Mono', monospace !important; }
        .agent-info { font-family: 'Space Mono', monospace; font-size: 12px; }
        footer { display: none !important; }
    """
) as studio:

    gr.Markdown("""
# ⚡ AGENT STUDIO — 12 LIVE AGENTS
**Qwen · DeepSeek · Ollama** | Tasklet + Code Brain agents ready to execute
    """)

    with gr.Tabs():

        # ── TAB 1: RUN AGENTS ──
        with gr.Tab("🚀 Run Agents"):
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("### 🤖 Select Agent")
                    agent_select = gr.Dropdown(
                        choices=AGENT_NAMES,
                        value=AGENT_NAMES[4],  # Workflow Director default
                        label="Agent",
                        interactive=True,
                    )
                    agent_info_box = gr.Markdown(
                        value=get_agent_info(AGENT_NAMES[4]),
                        elem_classes=["agent-info"]
                    )
                    agent_select.change(get_agent_info, inputs=agent_select, outputs=agent_info_box)

                with gr.Column(scale=2):
                    gr.Markdown("### 📝 Task Input")
                    task_input = gr.Textbox(
                        placeholder="Give your agent a task...\n\nExample: 'Review this Python function for bugs and performance issues: [paste code]'",
                        lines=6,
                        label="Task",
                        show_label=False,
                    )
                    with gr.Row():
                        run_btn = gr.Button("▶ RUN AGENT", variant="primary", scale=3)
                        clear_btn = gr.Button("⟳ CLEAR", scale=1)

                    gr.Markdown("### ✅ Output")
                    output_box = gr.Textbox(
                        lines=14,
                        label="Agent Response",
                        show_label=False,
                        interactive=False,
                        placeholder="Agent output will appear here...",
                    )

        # ── TAB 2: BRAIN CONFIG ──
        with gr.Tab("🧠 Brain Config"):
            gr.Markdown("### Connect your AI brain — pick one or switch anytime")

            brain_select = gr.Radio(
                choices=["Qwen (Gradio)", "DeepSeek API", "Ollama (Local)"],
                value="Qwen (Gradio)",
                label="Active Brain",
            )

            with gr.Group():
                gr.Markdown("#### 🟢 Qwen via Gradio (Recommended — already free)")
                qwen_url = gr.Textbox(
                    placeholder="Your Qwen Gradio Space URL e.g. https://your-space.hf.space",
                    label="Qwen Gradio URL",
                    type="text",
                )
                gr.Markdown("*Paste your existing Qwen Gradio Space URL above — it's already running so just connect it*")

            with gr.Group():
                gr.Markdown("#### 🔵 DeepSeek API (Pay per use — cheap)")
                deepseek_key = gr.Textbox(
                    placeholder="sk-...",
                    label="DeepSeek API Key",
                    type="password",
                )
                gr.Markdown("*Key stays private in your browser session only*")

            with gr.Group():
                gr.Markdown("#### 🟡 Ollama Local (Free — runs on your machine)")
                ollama_endpoint = gr.Textbox(
                    value="http://localhost:11434",
                    label="Ollama Endpoint",
                )
                ollama_model = gr.Textbox(
                    value="llama3",
                    label="Model name (llama3 / qwen3 / mistral etc)",
                )
                gr.Markdown("*Make sure Ollama is running locally first*")

        # ── TAB 3: ALL AGENTS ──
        with gr.Tab("📋 All Agents"):
            gr.Markdown("### All 12 agents — click any to load into runner")

            for group in ["TASKLET", "CODE BRAIN"]:
                gr.Markdown(f"#### {'◆' if group == 'CODE BRAIN' else '○'} {group} AGENTS")
                group_agents = {k: v for k, v in AGENTS.items() if v["group"] == group}
                for name, data in group_agents.items():
                    with gr.Accordion(f"{name} — {data['role']}", open=False):
                        gr.Markdown(f"""
**{data['description']}**

- **Inputs:** {data['inputs']}
- **Outputs:** {data['outputs']}
- **Hands off to:** {data['handoff']}

*System prompt:* {data['system'][:200]}...
                        """)
                        load_btn = gr.Button(f"Load {name} into Runner", size="sm")
                        load_btn.click(lambda n=name: n, outputs=agent_select)

        # ── TAB 4: LOG ──
        with gr.Tab("📊 Execution Log"):
            gr.Markdown("### Live execution log")
            log_box = gr.Textbox(
                lines=20,
                label="Log",
                show_label=False,
                interactive=False,
                value=format_log(),
                placeholder="Execution log will appear here...",
            )
            refresh_btn = gr.Button("⟳ Refresh Log")
            refresh_btn.click(format_log, outputs=log_box)

    # ── WIRE UP BUTTONS ──
    run_btn.click(
        fn=run_agent,
        inputs=[agent_select, task_input, brain_select, qwen_url, deepseek_key, ollama_endpoint, ollama_model],
        outputs=[output_box, log_box],
    )

    clear_btn.click(
        fn=clear_all,
        outputs=[task_input, output_box, log_box],
    )

# ─── LAUNCH ───────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    studio.launch(
        share=False,
        server_name="0.0.0.0",
        server_port=7860,
        show_error=True,
    )

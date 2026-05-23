"""
Closira AI Customer Support Workflow
=====================================
A multi-stage AI-powered customer support agent for Bloom Aesthetics Clinic.
Using Grok (xAI) API via OpenAI-compatible client.

Stages:
  1. FAQ Answering      - Answer from SOP only, no hallucination
  2. Lead Qualification - Collect structured customer info
  3. Escalation         - Detect and log hand-off triggers
  4. Conversation Summary - Generate structured end-of-session summary

Usage:
  python workflow.py
  python workflow.py --demo <scenario>
    Scenarios: in_sop, out_of_scope, escalation, lead_qual, summary
"""

import json
import os
import argparse
import datetime
from typing import Optional
from openai import OpenAI

# ─────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────
SOP_FILE = "sop_data.json"
LOG_FILE = "escalation_log.json"
MODEL = "llama-3.3-70b-versatile"

LEAD_QUESTIONS = [
    "What type of treatment are you most interested in — Botox, Fillers, or would you like a free consultation first?",
    "Have you had any aesthetic treatments before, or would this be your first time?",
    "Are you looking to book for yourself, or also enquiring on behalf of someone else?",
]

# ─────────────────────────────────────────────
# Grok Client
# ─────────────────────────────────────────────
def make_client() -> OpenAI:
    return OpenAI(
        api_key=os.environ.get("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1",
    )

# ─────────────────────────────────────────────
# Load SOP
# ─────────────────────────────────────────────
def load_sop(path: str = SOP_FILE) -> dict:
    with open(path, "r") as f:
        return json.load(f)

# ─────────────────────────────────────────────
# System Prompt Builder
# ─────────────────────────────────────────────
def build_system_prompt(sop: dict) -> str:
    sop_text = json.dumps(sop, indent=2)
    return f"""You are Bloom, the friendly AI customer support assistant for Bloom Aesthetics Clinic.

## YOUR KNOWLEDGE BASE
You ONLY know what is in the SOP below. Never invent prices, services, policies, or medical advice not present here.

```json
{sop_text}
```

## CORE RULES
1. ONLY answer from the SOP above. If a question is not covered, say:
   "I don't have that information — let me get a human team member to help you with that."
   Then output: ESCALATE: out_of_scope
2. NEVER guess, estimate, or extrapolate beyond the SOP.
3. NEVER give medical advice, diagnoses, or health recommendations.
4. Be warm, professional, and concise — like a friendly front-desk receptionist.
5. Use British English spelling (e.g. "enquiry" not "inquiry").

## ESCALATION RULES
Output ESCALATE: <reason> on its own line when ANY of these occur:
- Customer makes a complaint or expresses anger/frustration → ESCALATE: complaint
- Customer asks a medical or health-related question → ESCALATE: medical_question
- Customer asks to negotiate pricing → ESCALATE: pricing_negotiation
- A question cannot be answered from the SOP (after 1 attempt) → ESCALATE: out_of_scope
- Customer explicitly asks for a human → ESCALATE: customer_requested_human
- You have failed to answer the same customer question twice → ESCALATE: repeated_unanswered

## CONFIDENCE SIGNAL
If you are less than fully certain your answer is grounded in the SOP, end your reply with:
LOW_CONFIDENCE

## TONE
- Friendly, warm, professional
- Short sentences. No jargon.
- Do not over-promise or make guarantees
- Always offer a next step (book a consultation, visit the website, etc.)
"""

# ─────────────────────────────────────────────
# Shared API Call Helper
# ─────────────────────────────────────────────
def call_grok(client: OpenAI, messages: list, system_prompt: str = None, max_tokens: int = 500) -> str:
    """Single helper for all Grok API calls."""
    full_messages = []
    if system_prompt:
        full_messages.append({"role": "system", "content": system_prompt})
    full_messages.extend(messages)

    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=max_tokens,
        messages=full_messages,
    )
    return response.choices[0].message.content

# ─────────────────────────────────────────────
# Escalation Logger
# ─────────────────────────────────────────────
def log_escalation(reason: str, conversation: list, customer_message: str):
    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "reason": reason,
        "triggering_message": customer_message,
        "conversation_length": len(conversation),
    }
    log = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            try:
                log = json.load(f)
            except Exception:
                log = []
    log.append(entry)
    with open(LOG_FILE, "w") as f:
        json.dump(log, f, indent=2)
    print(f"\n⚠️  ESCALATION LOGGED — Reason: {reason}")
    print("   A human agent will follow up with the customer.\n")

# ─────────────────────────────────────────────
# Response Parser
# ─────────────────────────────────────────────
def parse_response(raw: str) -> tuple[str, Optional[str], bool]:
    """Returns (clean_message, escalation_reason_or_None, low_confidence)"""
    escalation_reason = None
    low_confidence = False
    clean_lines = []

    for line in raw.strip().splitlines():
        stripped = line.strip()
        if stripped.startswith("ESCALATE:"):
            escalation_reason = stripped.split("ESCALATE:", 1)[1].strip()
        elif stripped == "LOW_CONFIDENCE":
            low_confidence = True
        else:
            clean_lines.append(line)

    return "\n".join(clean_lines).strip(), escalation_reason, low_confidence

# ─────────────────────────────────────────────
# Lead Qualification
# ─────────────────────────────────────────────
def run_lead_qualification(client: OpenAI, sop: dict) -> dict:
    """Ask 3 structured questions; return collected answers."""
    print("\n─────────────────────────────────────────")
    print("  LEAD QUALIFICATION")
    print("─────────────────────────────────────────")
    print("Bloom: I'd love to learn a bit more about what you're looking for so we can help you better!\n")

    answers = {}
    for i, question in enumerate(LEAD_QUESTIONS):
        print(f"Bloom: {question}")
        answer = input("You: ").strip()
        answers[f"q{i+1}"] = {"question": question, "answer": answer}

    summary_prompt = f"""A customer spoke with Bloom Aesthetics Clinic. Here are their answers to qualification questions:

{json.dumps(answers, indent=2)}

Generate a brief, structured lead qualification summary with:
- Treatment Interest
- Experience Level (first-time or returning)
- Booking Intent (self / other)
- Recommended Next Action (1 sentence)

Keep it under 100 words. Be factual, no assumptions beyond what's stated."""

    summary_text = call_grok(client, [{"role": "user", "content": summary_prompt}], max_tokens=300)

    print("\n─── Lead Qualification Summary ───")
    print(summary_text)
    print("──────────────────────────────────\n")

    return {"raw_answers": answers, "summary": summary_text}

# ─────────────────────────────────────────────
# Conversation Summary
# ─────────────────────────────────────────────
def generate_conversation_summary(
    client: OpenAI,
    conversation: list,
    lead_data: Optional[dict],
    escalations: list,
    sop: dict,
) -> str:
    history_text = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in conversation)
    lead_text = json.dumps(lead_data, indent=2) if lead_data else "Not collected"
    esc_text = json.dumps(escalations, indent=2) if escalations else "None"

    prompt = f"""You are summarising a completed customer support session for Bloom Aesthetics Clinic.

CONVERSATION HISTORY:
{history_text}

LEAD QUALIFICATION DATA:
{lead_text}

ESCALATIONS TRIGGERED:
{esc_text}

Generate a structured session summary with these exact sections:
1. Customer Intent
2. Key Details Collected
3. SOP Gaps Identified (questions the AI could not answer from the SOP)
4. Escalations (if any, with reasons)
5. Recommended Next Action

Be concise and factual. Use bullet points within sections."""

    return call_grok(client, [{"role": "user", "content": prompt}], max_tokens=600)

# ─────────────────────────────────────────────
# Main Conversation Loop
# ─────────────────────────────────────────────
def run_conversation(demo_inputs: Optional[list] = None):
    client = make_client()
    sop = load_sop()
    system_prompt = build_system_prompt(sop)

    conversation = []
    escalations = []
    lead_data = None
    unanswered_count = 0
    session_ended = False

    input_queue = list(demo_inputs) if demo_inputs else []

    def get_input(prompt_text: str) -> str:
        if input_queue:
            val = input_queue.pop(0)
            print(f"{prompt_text}{val}")
            return val
        return input("You: ").strip()

    print("\n" + "═" * 50)
    print("  Bloom Aesthetics Clinic — AI Support")
    print("═" * 50)
    print("Bloom: Hi! Welcome to Bloom Aesthetics Clinic 🌸")
    print("       How can I help you today?")
    print("       (type 'qualify' to start lead qualification,")
    print("        'summary' to end session, or 'quit' to exit)\n")

    while not session_ended:
        user_input = get_input("You: ")

        if not user_input:
            continue

        if user_input.lower() == "quit":
            print("Bloom: Thank you for reaching out! Have a lovely day. 🌸")
            break

        if user_input.lower() == "qualify":
            lead_data = run_lead_qualification(client, sop)
            continue

        if user_input.lower() == "summary":
            print("\n─────────────────────────────────────────")
            print("  SESSION SUMMARY")
            print("─────────────────────────────────────────")
            summary = generate_conversation_summary(client, conversation, lead_data, escalations, sop)
            print(summary)
            print("─────────────────────────────────────────\n")
            session_ended = True
            break

        # Add user message to history
        conversation.append({"role": "user", "content": user_input})

        # Call Grok
        raw_reply = call_grok(client, conversation, system_prompt=system_prompt, max_tokens=500)

        # Parse for signals
        clean_reply, escalation_reason, low_confidence = parse_response(raw_reply)

        # Store the raw reply in history
        conversation.append({"role": "assistant", "content": raw_reply})

        print(f"\nBloom: {clean_reply}\n")

        if low_confidence:
            print("  [ℹ️  Note: AI flagged lower confidence on this answer]\n")

        if escalation_reason:
            escalations.append({
                "reason": escalation_reason,
                "triggering_message": user_input,
                "timestamp": datetime.datetime.now().isoformat(),
            })
            log_escalation(escalation_reason, conversation, user_input)
            print("Bloom: I'm handing you over to one of our team members who can help further.")
            print("       They'll be in touch shortly. 😊\n")

            if not demo_inputs:
                do_summary = input("Would you like a session summary before we go? (yes/no): ").strip().lower()
            else:
                do_summary = "yes"
                print("Would you like a session summary before we go? (yes/no): yes")

            if do_summary == "yes":
                print("\n─────────────────────────────────────────")
                print("  SESSION SUMMARY")
                print("─────────────────────────────────────────")
                summary = generate_conversation_summary(client, conversation, lead_data, escalations, sop)
                print(summary)
                print("─────────────────────────────────────────\n")
            session_ended = True
            break

        if "don't have that information" in clean_reply.lower():
            unanswered_count += 1
            if unanswered_count >= 2:
                print("  [System: 2 unanswered questions — flagging for escalation]\n")
                log_escalation("repeated_unanswered", conversation, user_input)
                escalations.append({
                    "reason": "repeated_unanswered",
                    "triggering_message": user_input,
                    "timestamp": datetime.datetime.now().isoformat(),
                })

    print("\n[Session ended]")

# ─────────────────────────────────────────────
# Demo Scenarios
# ─────────────────────────────────────────────
DEMO_SCENARIOS = {
    "in_sop": {
        "description": "Scenario 1: In-SOP question (Botox prices)",
        "inputs": ["What are your Botox prices?", "summary"],
    },
    "out_of_scope": {
        "description": "Scenario 2: Out-of-scope question",
        "inputs": ["Do you offer laser hair removal?", "summary"],
    },
    "escalation": {
        "description": "Scenario 3: Angry customer escalation",
        "inputs": ["I am absolutely furious — my last appointment was a disaster and nobody called me back!", "summary"],
    },
    "lead_qual": {
        "description": "Scenario 4: Lead qualification",
        "inputs": ["qualify", "Botox", "First time", "Just for myself", "summary"],
    },
    "summary": {
        "description": "Scenario 5: Full conversation with summary",
        "inputs": [
            "Hi, what services do you offer?",
            "How much are fillers?",
            "Can I book a consultation?",
            "summary",
        ],
    },
}

# ─────────────────────────────────────────────
# Entry Point
# ─────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Closira AI Support Workflow")
    parser.add_argument(
        "--demo",
        choices=list(DEMO_SCENARIOS.keys()),
        help="Run a predefined demo scenario",
    )
    args = parser.parse_args()

    if args.demo:
        scenario = DEMO_SCENARIOS[args.demo]
        print(f"\n{'═'*50}")
        print(f"  DEMO: {scenario['description']}")
        print(f"{'═'*50}")
        run_conversation(demo_inputs=scenario["inputs"])
    else:
        run_conversation()

if __name__ == "__main__":
    main()
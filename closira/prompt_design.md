# Prompt Design — Closira AI Customer Support Workflow

## Overview

This document explains every prompt and design decision in the Bloom Aesthetics Clinic AI support workflow. The system uses Anthropic's Claude API and is structured as a multi-stage, single-context conversation.

---

## 1. System Prompt

```
You are Bloom, the friendly AI customer support assistant for Bloom Aesthetics Clinic.

## YOUR KNOWLEDGE BASE
You ONLY know what is in the SOP below. Never invent prices, services, policies, or medical advice not present here.

[SOP injected as JSON]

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
```

---

## 2. Design Decisions

### 2.1 SOP Injection as JSON
The full SOP is injected directly into the system prompt as a JSON block. This gives the model a structured, unambiguous source of truth. JSON format was chosen over plain text because:
- It is machine-readable and reduces ambiguity (e.g. prices are typed as numbers with a `currency` field)
- It maps naturally to how Claude processes structured data
- It allows easy extension (add a new service object without rewriting prose)

### 2.2 Explicit Prohibition of Hallucination
The system prompt uses two complementary strategies:
1. **Positive constraint**: "You ONLY know what is in the SOP below."
2. **Scripted fallback**: A prescribed exact phrase ("I don't have that information...") is provided for out-of-scope questions. This removes the model's temptation to be helpful by guessing — it has a safe, approved reply to reach for.

Providing a pre-written fallback is more reliable than simply saying "don't make things up", because it eliminates the model's need to decide how to phrase a refusal.

### 2.3 Structured Output Signals
The model is instructed to emit machine-readable signals inline with its natural language response:
- `ESCALATE: <reason>` — triggers the escalation handler in Python
- `LOW_CONFIDENCE` — flags uncertainty without breaking conversation flow

These signals are parsed by `parse_response()` in `workflow.py` and stripped from the message shown to the customer. This keeps the customer-facing experience clean while giving the system structured hooks to act on.

Choosing inline signals over a separate structured output format (e.g. JSON) avoids the overhead of parsing a multi-field JSON response on every turn, and keeps the prompt simpler.

---

## 3. Hallucination Prevention

| Layer | Mechanism |
|---|---|
| **System prompt** | Explicit rule: "ONLY answer from the SOP." |
| **Prescribed fallback** | Pre-written phrase for unanswerable questions, removing the model's need to improvise |
| **Medical exclusion** | Explicit rule: "NEVER give medical advice" — aesthetic clinics carry high liability risk here |
| **Tone constraint** | "Do not over-promise or make guarantees" — prevents vague reassurances that imply facts |
| **SOP as ground truth** | The SOP is injected verbatim so the model can match queries directly to source data, reducing inferential gaps |

The combination of a hard constraint, a scripted fallback, and a confidence signal creates three independent safety layers that must all fail before the model could hallucinate.

---

## 4. Confidence-Based Escalation

### Detection Method
Escalation is detected through two mechanisms:

**A. Explicit model signal (`ESCALATE:` tag)**

The model is instructed to output `ESCALATE: <reason>` as a line in its response whenever it hits a defined trigger. This is parsed by the Python layer. The reason is logged with a timestamp and the triggering message.

Design rationale: using a structured tag rather than asking the model to "decide internally" ensures deterministic detection. The model doesn't need to reason about whether to escalate — it follows a rule and emits a token.

**B. Programmatic heuristic (unanswered count)**

The Python layer tracks how many times the model's reply contained the fallback phrase "I don't have that information". After 2 such replies, it logs an escalation with reason `repeated_unanswered` regardless of whether the model emitted an `ESCALATE:` tag. This catches edge cases where the model is politely deflecting without triggering the tag.

### Escalation Triggers

| Trigger | Reason Code | Detection |
|---|---|---|
| Complaint or anger | `complaint` | Model instruction + sentiment in input |
| Medical question | `medical_question` | Model instruction |
| Pricing negotiation | `pricing_negotiation` | Model instruction |
| Out-of-scope question | `out_of_scope` | Model instruction + fallback phrase |
| Customer requests human | `customer_requested_human` | Model instruction |
| 2+ unanswered questions | `repeated_unanswered` | Programmatic counter |

### Logging
All escalation events are written to `escalation_log.json` with:
- ISO 8601 timestamp
- Reason code
- Triggering customer message
- Conversation length at time of escalation

---

## 5. Tone and Persona

The AI is named **Bloom** — matching the clinic brand — to give the interaction a named, personal feel.

**Communication style:**
- **Warmth over formality**: SMB customers expect friendliness, not corporate language. The system prompt anchors this with: "like a friendly front-desk receptionist."
- **Conciseness**: Short sentences. No walls of text. Aesthetic clinic customers are often making emotional or personal decisions and don't want to read long paragraphs.
- **British English**: The clinic is UK-based (prices in GBP). Matching the locale avoids jarring mismatches ("enquiry" not "inquiry").
- **Next-step orientation**: Every response should end with an actionable offer (book a consultation, visit the website). This mirrors good SMB sales practice and keeps the conversation moving forward.
- **No over-promising**: Aesthetic treatments involve medical liability. The tone is helpful but careful — the AI never says "you'll love it" or "guaranteed results."

---

## 6. Conversation Flow Architecture

```
Customer message
      │
      ▼
[System prompt + full conversation history]
      │
      ▼
Claude response (raw)
      │
      ├── parse ESCALATE: tag ──► log + hand-off message
      ├── parse LOW_CONFIDENCE ──► surface note to operator
      └── clean message ──► print to customer
```

The full conversation history is passed on every turn (standard multi-turn API usage). This gives the model context for follow-up questions without requiring external memory.

The four stages (FAQ → Lead Qual → Escalation → Summary) are orchestrated at the Python layer rather than within a single prompt, keeping concerns separated and each stage independently testable.

---

## 7. Lead Qualification Prompt

The lead qualification uses a separate, simpler prompt at the end of data collection:

```
A customer spoke with Bloom Aesthetics Clinic. Here are their answers...
Generate a brief, structured lead qualification summary with:
- Treatment Interest
- Experience Level
- Booking Intent
- Recommended Next Action
Keep it under 100 words. Be factual, no assumptions.
```

Design rationale: this is a summarisation task, not a conversational one. Using a one-shot prompt (no system prompt, no history) is sufficient and cheaper, and the word limit prevents padding.

---

## 8. Conversation Summary Prompt

```
You are summarising a completed customer support session...
Generate a structured session summary with:
1. Customer Intent
2. Key Details Collected
3. SOP Gaps Identified
4. Escalations (if any)
5. Recommended Next Action
Be concise and factual. Use bullet points within sections.
```

The summary prompt includes:
- Full conversation history (so the model has all context)
- Lead qualification data (if collected)
- Escalation log (if triggered)

This means the summary is a synthesis across all three data sources, giving a complete picture for the human agent or business owner reviewing the session.

---

## 9. Known Limitations and Trade-offs

| Limitation | Impact | Mitigation |
|---|---|---|
| No persistent memory between sessions | Each session starts fresh | Logs are written to `escalation_log.json` for review |
| Escalation detection relies on model following instructions | Rare instruction-following failures possible | Programmatic unanswered-count backstop added |
| SOP is fully injected on every turn | Slightly increases token usage | SOP is small; no practical impact at this scale |
| No authentication or multi-user session isolation | Single-user CLI only | Acceptable for prototype; production would add session IDs |
| Lead qualification is linear (fixed 3 questions) | Less adaptive than conversational qualification | Sufficient for SMB use case; can be made dynamic later |

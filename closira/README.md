# Closira AI Customer Support Workflow

An AI-powered customer support agent for **Bloom Aesthetics Clinic** — built as a Python CLI using the Anthropic Claude API.

## What It Does

Handles a full customer support conversation across four stages:

| Stage | Description |
|---|---|
| **FAQ Answering** | Answers inbound questions from the SOP only. Never hallucinate. |
| **Lead Qualification** | Asks 3 structured questions to qualify the customer and produces a summary. |
| **Escalation Detection** | Detects complaints, out-of-scope questions, anger, medical questions, and hands off to a human with a logged reason. |
| **Conversation Summary** | Generates a structured end-of-session summary: intent, details, SOP gaps, escalations, and next action. |

---

## Project Structure

```
closira/
├── workflow.py              # Main AI workflow (all four stages)
├── sop_data.json            # SOP source of truth (Bloom Aesthetics Clinic)
├── prompt_design.md         # Full prompt design documentation
├── escalation_log.json      # Auto-generated escalation log (created on first escalation)
├── requirements.txt         # Python dependencies
├── README.md                # This file
└── test_transcripts/
    ├── 01_in_sop_question.md
    ├── 02_out_of_scope.md
    ├── 03_escalation_complaint.md
    ├── 04_lead_qualification.md
    └── 05_full_conversation_summary.md
```

---

## Setup

### Prerequisites
- Python 3.9+
- An Anthropic API key ([get one here](https://console.anthropic.com/))

### Install

```bash
git clone <your-repo-url>
cd closira
pip install -r requirements.txt
```

### Set your API key

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

Or create a `.env` file and load it:

```
ANTHROPIC_API_KEY=sk-ant-...
```

---

## Running the Workflow

### Interactive mode (real conversation)

```bash
python workflow.py
```

During the conversation you can type:
- Any customer message — AI responds from the SOP
- `qualify` — starts the 3-question lead qualification flow
- `summary` — ends the session and generates a structured summary
- `quit` — exits immediately

### Demo scenarios

Run any of the five predefined test scenarios:

```bash
python workflow.py --demo in_sop        # Scenario 1: Botox price question
python workflow.py --demo out_of_scope  # Scenario 2: Unknown service enquiry
python workflow.py --demo escalation    # Scenario 3: Angry customer complaint
python workflow.py --demo lead_qual     # Scenario 4: Lead qualification flow
python workflow.py --demo summary       # Scenario 5: Multi-turn with summary
```

---

## Dependencies

```
anthropic>=0.25.0
```

Install with:

```bash
pip install -r requirements.txt
```

---

## SOP Data

The AI's knowledge base is `sop_data.json`. It covers:
- **Business**: Bloom Aesthetics Clinic, Mon–Sat 9 AM–7 PM
- **Services**: Botox (from £200), Dermal Fillers (from £250), Free Consultations
- **Booking**: Via WhatsApp or website, 24hr cancellation policy
- **Escalation triggers**: complaints, medical questions, pricing negotiation, out-of-scope questions

To adapt this for a different business, replace `sop_data.json` with your own data in the same structure. The system prompt dynamically injects the SOP on each run.

---

## Escalation Log

Every escalation event is appended to `escalation_log.json`:

```json
[
  {
    "timestamp": "2025-08-15T14:32:11.204Z",
    "reason": "complaint",
    "triggering_message": "I am absolutely furious...",
    "conversation_length": 3
  }
]
```

Reason codes: `complaint`, `medical_question`, `pricing_negotiation`, `out_of_scope`, `customer_requested_human`, `repeated_unanswered`

---

## Trade-offs and Known Limitations

| Limitation | Notes |
|---|---|
| **No persistent memory** | Each session is independent. Logs are written to disk for review. |
| **CLI only** | No web UI or WhatsApp integration — this is a prototype workflow demonstrating the AI logic layer. |
| **Single-user** | No session isolation. Production deployment would add session IDs and per-user state. |
| **Fixed lead questions** | 3 static questions. Could be made dynamic (adaptive branching) in a production system. |
| **Escalation relies on model instruction-following** | A programmatic unanswered-count backstop is added as a second safety layer, but very rare model failures are possible. |
| **Token cost** | Full SOP + conversation history sent on every turn. Negligible at this scale; a RAG layer could reduce cost for larger SOPs. |

---

## Prompt Design

See [`prompt_design.md`](./prompt_design.md) for full documentation of:
- System prompt with design rationale
- Hallucination prevention strategy
- Confidence-based escalation logic
- Tone and persona decisions

---

## Model

Uses `claude-sonnet-4-20250514` via the Anthropic Messages API.

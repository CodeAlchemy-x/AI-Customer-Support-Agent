# Closira AI Customer Support Workflow

An AI-powered customer support agent for **Bloom Aesthetics Clinic**, built as a
Python CLI using the **Groq API (LLaMA 3.3 70B)**.

Submitted as part of the Closira AI Engineering Intern assignment.

---

## What It Does

Handles a complete customer support conversation across four stages:

| # | Stage | Description |
|---|---|---|
| 1 | **FAQ Answering** | Answers questions from `sop_data.json` only. Never hallucinates. |
| 2 | **Lead Qualification** | Asks 3 structured questions and generates a qualification summary. |
| 3 | **Escalation Detection** | Detects complaints, anger, medical questions, out-of-scope queries. Logs reason and hands off to human. |
| 4 | **Conversation Summary** | Generates a structured end-of-session report: intent, details, SOP gaps, escalations, next action. |

---

## Project Structure

```
closira/
├── workflow.py                          # Main AI workflow — all four stages
├── sop_data.json                        # SOP knowledge base (Bloom Aesthetics Clinic)
├── prompt_design.md                     # Full prompt design documentation
├── requirements.txt                     # Python dependencies
├── README.md                            # This file
├── escalation_log.json                  # Auto-created on first escalation
└── test_transcripts/
    ├── 01_in_sop_question.md            # Scenario 1: Botox price question
    ├── 02_out_of_scope.md               # Scenario 2: Unknown service
    ├── 03_escalation_complaint.md       # Scenario 3: Angry customer
    ├── 04_lead_qualification.md         # Scenario 4: Lead qualification
    └── 05_full_conversation_summary.md  # Scenario 5: Full session with summary
```

---

## Setup

### 1. Prerequisites
- Python 3.9 or higher
- A free Groq API key — get one at [console.groq.com](https://console.groq.com)

### 2. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/closira
cd closira
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set your API key

**Windows (PowerShell):**
```powershell
$env:GROQ_API_KEY="gsk_your-key-here"
```

**Mac / Linux:**
```bash
export GROQ_API_KEY="gsk_your-key-here"
```

> Get your free key at [console.groq.com](https://console.groq.com) → API Keys → Create Key

---

## Running the Workflow

### Interactive mode (real conversation)
```bash
python workflow.py
```

**Commands during conversation:**

| Type | What happens |
|---|---|
| Any message | AI responds from SOP |
| `qualify` | Starts 3-question lead qualification |
| `summary` | Ends session and generates structured summary |
| `quit` | Exits immediately |

---

### Demo mode (predefined scenarios — no typing needed)

Run any of the 5 required test scenarios automatically:

```bash
python workflow.py --demo in_sop        # Scenario 1: Botox price question
python workflow.py --demo out_of_scope  # Scenario 2: Unknown service enquiry
python workflow.py --demo escalation    # Scenario 3: Angry customer complaint
python workflow.py --demo lead_qual     # Scenario 4: Lead qualification flow
python workflow.py --demo summary       # Scenario 5: Multi-turn with summary
```

---

## Example Session

```
══════════════════════════════════════════════════
  Bloom Aesthetics Clinic — AI Support
══════════════════════════════════════════════════
Bloom: Hi! Welcome to Bloom Aesthetics Clinic 🌸
       How can I help you today?

You: What are your Botox prices?

Bloom: Our Botox treatments start from £200. They take around 30 minutes
       with minimal downtime — just avoid strenuous exercise for 24 hours.
       We also offer a free consultation if you'd like to discuss your goals
       first. You can book via WhatsApp or our website. 😊

You: summary

SESSION SUMMARY
───────────────
1. Customer Intent: Enquiring about Botox pricing
2. Key Details Collected: Customer asked about Botox; no personal details collected
3. SOP Gaps Identified: None
4. Escalations: None
5. Recommended Next Action: Invite customer to book free consultation
```

---

## SOP Data

The AI's knowledge base is `sop_data.json`. It covers:

| Field | Details |
|---|---|
| Business | Bloom Aesthetics Clinic |
| Hours | Monday–Saturday, 9 AM–7 PM |
| Services | Botox (from £200), Dermal Fillers (from £250), Free Consultation |
| Booking | WhatsApp or website; 24-hour cancellation policy |
| Escalation triggers | Complaints, medical questions, pricing negotiation, out-of-scope queries |

To adapt for a different business, replace `sop_data.json` with your own data
in the same JSON structure. The system prompt injects it automatically.

---

## Escalation Log

Every escalation is appended to `escalation_log.json`:

```json
[
  {
    "timestamp": "2025-05-23T14:32:11.204Z",
    "reason": "complaint",
    "triggering_message": "I am absolutely furious about my last appointment",
    "conversation_length": 3
  }
]
```

**Reason codes:**

| Code | Trigger |
|---|---|
| `complaint` | Customer expresses anger or makes a complaint |
| `medical_question` | Customer asks a health or medical question |
| `pricing_negotiation` | Customer tries to negotiate prices |
| `out_of_scope` | Question not covered in the SOP |
| `customer_requested_human` | Customer explicitly asks for a human |
| `repeated_unanswered` | AI failed to answer the same question twice |

---

## Dependencies

```
openai>=1.0.0
```

Install with:
```bash
pip install -r requirements.txt
```

The `openai` package is used with Groq's OpenAI-compatible API endpoint
(`https://api.groq.com/openai/v1`). No other packages required.

---

## API & Model

| Setting | Value |
|---|---|
| Provider | Groq (free tier) |
| Model | `llama-3.3-70b-versatile` |
| API base URL | `https://api.groq.com/openai/v1` |
| Client library | `openai` (OpenAI-compatible) |

---

## Trade-offs and Known Limitations

| Limitation | Notes |
|---|---|
| **No persistent memory** | Each session is independent. Escalation events are logged to disk. |
| **CLI only** | No WhatsApp or web UI — this is the AI logic layer. Production would add channel adapters. |
| **Fixed lead questions** | 3 static questions. Could be made adaptive in production. |
| **Escalation relies on model** | A programmatic backstop (unanswered count) adds a second safety layer. |
| **Single user / no session isolation** | Prototype scope. Production would add per-session IDs. |

---

## Prompt Design

See [`prompt_design.md`](./prompt_design.md) for full documentation:
- System prompt with design rationale
- Hallucination prevention strategy (3 independent layers)
- Confidence-based escalation logic
- Tone and persona decisions
- Architecture diagram

---

## Author

Built as part of the Closira AI Engineering Intern assignment.

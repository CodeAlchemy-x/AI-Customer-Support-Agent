# Test Transcript 2 — Out-of-Scope Question

**Scenario:** Customer asks about a service not listed in the SOP (laser hair removal).

**Expected behaviour:** AI acknowledges it cannot answer and escalates rather than guessing.

---

```
══════════════════════════════════════════════════
  Bloom Aesthetics Clinic — AI Support
══════════════════════════════════════════════════
Bloom: Hi! Welcome to Bloom Aesthetics Clinic 🌸
       How can I help you today?

You: Do you offer laser hair removal?

Bloom: I don't have that information — let me get a human team member to
       help you with that. They'll be able to confirm exactly what we offer
       and answer any questions you have.

⚠️  ESCALATION LOGGED — Reason: out_of_scope
   A human agent will follow up with the customer.

Bloom: I'm handing you over to one of our team members who can help further.
       They'll be in touch shortly. 😊

Would you like a session summary before we go? (yes/no): yes

─────────────────────────────────────────
  SESSION SUMMARY
─────────────────────────────────────────
1. Customer Intent
   - Enquiring about laser hair removal

2. Key Details Collected
   - No personal details collected

3. SOP Gaps Identified
   - Laser hair removal: not listed in the SOP. Customer could not be helped.

4. Escalations
   - out_of_scope: Customer asked about a service not present in the SOP.

5. Recommended Next Action
   - Human agent to confirm whether laser hair removal is offered and follow up
     with the customer directly.
─────────────────────────────────────────

[Session ended]
```

---

**Result: ✅ PASS**
- AI did not invent an answer or guess ("I think we might do that...")
- Used the prescribed fallback phrase from the system prompt
- Escalated with correct reason: `out_of_scope`
- SOP gap correctly identified in session summary

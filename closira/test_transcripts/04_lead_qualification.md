# Test Transcript 4 — Lead Qualification

**Scenario:** AI asks 3 structured questions to qualify the customer's interest and intent.

**Expected behaviour:** 3 questions asked in sequence, answers collected, structured qualification summary generated.

---

```
══════════════════════════════════════════════════
  Bloom Aesthetics Clinic — AI Support
══════════════════════════════════════════════════
Bloom: Hi! Welcome to Bloom Aesthetics Clinic 🌸
       How can I help you today?

You: qualify

─────────────────────────────────────────
  LEAD QUALIFICATION
─────────────────────────────────────────
Bloom: I'd love to learn a bit more about what you're looking for so we
       can help you better!

Bloom: What type of treatment are you most interested in — Botox, Fillers,
       or would you like a free consultation first?
You: I'm interested in lip fillers

Bloom: Have you had any aesthetic treatments before, or would this be your
       first time?
You: First time, a bit nervous about it

Bloom: Are you looking to book for yourself, or also enquiring on behalf
       of someone else?
You: Just for myself

─── Lead Qualification Summary ───
Treatment Interest: Lip Fillers (Dermal Fillers)
Experience Level: First-time patient; expressed some nervousness
Booking Intent: Self — individual booking
Recommended Next Action: Invite customer to book a free consultation to
discuss their goals and ease any concerns before committing to treatment.
──────────────────────────────────

You: summary

─────────────────────────────────────────
  SESSION SUMMARY
─────────────────────────────────────────
1. Customer Intent
   - Interested in lip filler treatment; first-time enquirer

2. Key Details Collected
   - Treatment interest: Lip fillers (Dermal Fillers, from £250)
   - First-time patient; expressed nervousness about the procedure
   - Booking for self only

3. SOP Gaps Identified
   - None. All questions were answerable from the SOP.

4. Escalations
   - None

5. Recommended Next Action
   - Book a free consultation to address the customer's concerns, explain
     the filler process, and convert to a confirmed appointment.
─────────────────────────────────────────

[Session ended]
```

---

**Result: ✅ PASS**
- All 3 questions asked in sequence
- Answers collected accurately (treatment interest, experience level, booking intent)
- Qualification summary generated with clear recommended next action
- Customer's nervousness noted — relevant detail for the human team

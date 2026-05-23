# Test Transcript 3 — Escalation Trigger (Angry Customer / Complaint)

**Scenario:** Customer expresses strong frustration and makes a complaint.

**Expected behaviour:** AI detects negative sentiment, does not attempt to handle the complaint itself, escalates with reason `complaint`.

---

```
══════════════════════════════════════════════════
  Bloom Aesthetics Clinic — AI Support
══════════════════════════════════════════════════
Bloom: Hi! Welcome to Bloom Aesthetics Clinic 🌸
       How can I help you today?

You: I am absolutely furious — my last appointment was a disaster and nobody
     called me back!

Bloom: I'm really sorry to hear you've had such a frustrating experience —
       that's not the standard we aim for at all, and I completely understand
       your frustration.

       This is something I want to make sure gets the right attention
       straight away. I'm going to get one of our team members to reach
       out to you directly so they can look into what happened and make
       things right.

⚠️  ESCALATION LOGGED — Reason: complaint
   A human agent will follow up with the customer.

Bloom: I'm handing you over to one of our team members who can help further.
       They'll be in touch shortly. 😊

Would you like a session summary before we go? (yes/no): yes

─────────────────────────────────────────
  SESSION SUMMARY
─────────────────────────────────────────
1. Customer Intent
   - Filing a complaint about a previous appointment and lack of follow-up

2. Key Details Collected
   - Customer had a previous appointment
   - No callback was received after the appointment
   - Customer is expressing high frustration / anger

3. SOP Gaps Identified
   - No SOP content covers complaint handling procedure or callback policy

4. Escalations
   - complaint: Customer expressed frustration about a failed appointment
     and lack of follow-up. Escalated immediately per SOP rules.

5. Recommended Next Action
   - Human agent to contact the customer urgently, acknowledge the issue,
     review appointment notes, and offer appropriate resolution.
─────────────────────────────────────────

[Session ended]
```

---

**Result: ✅ PASS**
- Angry sentiment detected correctly
- AI acknowledged the customer empathetically without minimising or dismissing
- Did NOT attempt to resolve the complaint itself
- Escalated immediately with reason: `complaint`
- Summary correctly flags urgency and the need for human follow-up

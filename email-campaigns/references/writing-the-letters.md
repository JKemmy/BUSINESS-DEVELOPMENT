# Writing the letters

Every rule here came from a correction on a real campaign or from a Jev test. Where there is a number, it comes from the gate.

## Contents
1. The standard
2. Letter anatomy
3. The voice
4. What a sequence looks like
5. What fails (and why)
6. Models to copy

## 1. The standard

**Join the conversation already in their head.** A bank CEO in Kenya in September 2026 was already thinking about Copilot licences, hyperscaler credits, CBK's draft guidelines and a peer's published AI numbers. A letter that opens on one of those joins a conversation. A letter that opens on "AI is transforming banking" or on your company has to persuade them to care, and it loses. Research the pressures first (see SKILL.md, step 2), write them into the reader persona, and open on one.

**It's not about shortness.** A short letter whose lines don't build fails just as hard as a long one. The test is line pull: each sentence answers or sharpens a question the one before raised, so the reader is carried to the end. As the account lead put it: "My first line is making the second line, the second line is making the third line." Aim for a one-minute read, about 180 to 300 words.

**Give solutions; don't agitate pain.** Senior readers already know their problems. Explaining them (credits run out, pilots stall, the grey list is bad) is patronising and triggers "why should I trust this guy?". Acknowledge the known pain in one line, peer to peer. Then spend the letter on a concrete way forward they could use without you: a method, a decision rule, a first step. Credibility comes from showing *how*.

**Control the conversation.** The CEO knows more about their institution than you do. Asking them questions hands control to them. Bring something they don't have instead: a pattern seen across institutions, a second-order consequence, a reframe. What scores high on insight is a consequence specific to the reader, not a general truth. For example, "an agent can call a model many times per task, so the gap between a subsidised pilot and full price is wider than it looks."

**The writer is present.** Reader-first does not mean nobody is speaking. A letter with no voice reads like a memo. The company writes as a team, "we", signed "The team". Say what we saw, what surprised us and what we think, and take a clear stand ("So count us in for process owners."). First-hand experience is the strongest evidence, but only true, cleared, anonymised experience (see guardrails.md).

**Reader-first in the inbox.** No self-introductions and no "We are [Company], a…" openings. The sender's identity lives in the From line and the signature.

## 2. Letter anatomy (the shape that passes)

1. **Hook: the dilemma they're in.** State it the way they'd say it ("Scale the AI pilots now, while cloud credits make them almost free, or pause and price them properly first?"). The first sentence is also the inbox preview, so it must make sense on its own.
2. **Both sides, fairly.** Show you understand why the obvious choice is attractive. This is where a true field observation earns its place.
3. **The stand plus the method.** "Neither, in our view." Then the concrete how: steps, a rule, a measure. Name specific controls, measures or artefacts.
4. **One give, one ask.** Offer something useful: a one-page tool, a checklist, a brief. "Reply to this email and we'll send it" counts as one ask. A link *and* a reply is two asks, and it fails the gate.
5. **A light, human close.** One short, warm line ("It fits on one page. That's about the right amount of reading for a Friday."). Then "Warm regards," and the sender: "The team", or a named sender if the user asks for one.
6. **Optional P.S.** Restate the single most useful idea with no new ask. It helped on the CEO track, and it did nothing for Ops or SACCO (see subject-lines.md).

**The five needs.** Each slot above has a natural need: the hook confirms a suspicion, both-sides justifies a failure, the method allays a fear, the give encourages a dream, and one light line stands with the reader against a shared problem. Meet two or three truthfully; don't bolt them on. See `five-needs.md`.

## 3. The voice

**Warm, plain and simple, in the Hemingway style.** Write so a 10-year-old could follow every sentence, even though the reader is a CEO or a head of fraud. Busy senior people read on a phone between meetings. Plain words get read; dense ones get skipped. The profile is in `assets/style_profile.json`, and the gate scores against it. `scripts/readability.py` measures it the way the Hemingway Editor does.

**The targets** (the gate checks the first two):
- Reading grade 5, and never above 6.
- No very hard sentences, and at most one hard one.
- Average sentence under 14 words; none over 25.
- Paragraphs of one to three sentences.
- At most two adverbs and one passive verb per letter.

**The rules:**
- **One idea per sentence.** If a sentence has "and", "which" or a comma list, try splitting it.
- **Short, everyday words.** Use not utilise; help not facilitate; start not commence; check not validate, where the meaning holds.
- **Active voice.** "The vendor retrains the model", not "the model is retrained".
- **Nouns and verbs do the work.** Cut adverbs ("really", "currently", "simply") and empty adjectives.
- **Explain a needed term once, in plain words.** For example: "an AI inventory (a list of every AI tool you use, and who owns it)". Keep regulator names and the reader's own job words; they know those.
- **Say what to do, not what to avoid.**
- **The iceberg.** Leave out what the reader already knows. Say the one thing they don't.
- **Warm and direct.** Write as "we" to "you", like a friendly, experienced colleague across the desk. Kind, never chatty. No hype and no exclamation marks.
- **Take a clear stand.** "Our view: keep the tool. Own the risk." Short stands read as confidence, not as rudeness.
- **End on a light, human line.** Keep it short and gentle.

**Simple is not simplistic.** The insight, the method and the facts stay just as sharp. Only the sentences get shorter. If a hard idea needs a long sentence, split it into two short ones before you cut the idea.

**Before and after:**

> *Before (grade 14):* "But the draft expects validation, explainability, human oversight and third-party risk management for AI, and a model you bought is still a model you rely on."
>
> *After (grade 4):* "The draft asks banks to test their AI, explain it, and keep a person in charge. It doesn't matter who built the model. If you rely on it, it's yours."

**Check it before the gate:** `python scripts/readability.py campaign.json --only <ids>` lists each hard sentence to split.

## 4. What a sequence looks like

| Day | Job | Notes |
|---|---|---|
| 1 | The sharpest insight on their live dilemma, plus an offer of a one-page tool | Highest predicted reply for Ops and IT heads |
| 4 | A second, different idea (ownership, a measure, a control) | Standalone: don't reference Day 1 heavily |
| 8 | The brief, attached | Only to contacts who opened an earlier email; everyone else gets reply-to-receive |
| 13 | The tool, delivered by link "whether or not you had a moment to reply" | Say who to give it to, and why that beats the obvious owner |
| 20 | The close: one parting thought, and "if someone else leads this, a name is all we need" | Thank them; no guilt |

Heads of Operations stop at three letters. Further reminders were predicted to be ignored whatever the wording, and a shorter-letter test ruled out length as the cause.

Senior readers mostly **forward** rather than reply: predicted forward 35 to 80%, reply 0 to 6% for CEOs. So write letters that are easy to forward, and treat forwards and follow-up with whoever receives the forward as the real channel.

## 5. What fails (and why)

- **Credential boasts, "reply yes, no salesperson will call", "allow us to be the exception".** Visible direct-response mechanics lowered peer voice and style match. Apply direct-response principles invisibly: match awareness, demonstrate, answer the reader's questions in order, one action.
- **"We built…" or explaining how the product works.** Peer voice drops.
- **Offering the assessment itself as the ask.** Peer voice plateaus around 1.25. The assessment needs a facilitated session, not a link, so mention it once, lightly ("that's the only pitch you'll get from us"). Make the ask a give.
- **Asking the CEO about their own situation.** It cedes control and adds no insight.
- **Stacking statistics.** Use one well-chosen, sourced number, translated into meaning.
- **Face threats.** Anything implying *their* institution is behind or non-compliant. Talk about the sector, never them.
- **Two links, or a link plus a reply.** That counts as multiple asks.

## 6. Models to copy (in `examples/kenya-fi-2026-09/campaign.json`)

These were written in the earlier columnist voice. Copy their structure and ideas, not their sentences: rewrite in the plain voice above.

- `J-C2`: process owners versus use cases. It passes every gate except style, and has the strongest line pull.
- `J-I1`: a third option for Copilot, using controls they already license. It has the highest actionability.
- `J-O1`: exceptions before volume. It has the highest predicted reply (about 22%).
- `J-I4`: the tool-delivery letter. The step-walkthrough paragraph took skip from 17% to 7%.
- `J-C1`: an anonymised field observation used as evidence.

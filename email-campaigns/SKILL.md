---
name: email-campaigns
description: Plan, write, test and package cold email and drip campaigns to senior leaders (bank, microfinance, SACCO, insurer, pension and other financial-institution CEOs and heads of Ops, IT, risk). Every campaign starts with deep web research (Exa and Firecrawl) across regulators, consulting reports (McKinsey, BCG, Bain, PwC, Deloitte, EY, KPMG, YC and others) and leaders' LinkedIn and X posts, with each finding scored for relevance by Jev/TypeSafe. Letters are written in a warm, plain, Hemingway-style voice (reading grade 5 to 6) and checked by a Jev "senior reader" gate that predicts delete, ignore, forward or reply. Subject lines and pre-headers are picked by an inbox test. The output is a branded PDF plus paste-ready GoHighLevel copy. Use this skill whenever someone on the team wants to write or fix an outreach email, a nurture or follow-up sequence, a cold email to executives, subject lines or preview text, a GHL email workflow, or asks "will this email land with a CEO?", "why isn't our email getting replies?" or "analyse this email", even if they don't say "campaign" or "skill". Not for LinkedIn posts or blogs; use a social media skill for those.
---

# Email campaigns

This skill turns a brief ("a 5-email sequence to SACCO CEOs about X") into letters a busy executive reads, forwards and eventually replies to. Every step exists because an earlier campaign taught us it matters. The worked example is `examples/kenya-fi-2026-09/`: 18 letters, 4 tracks, with its final Jev results and PDF. Open it whenever you're unsure what "good" looks like.

The core belief: **an email lands when it joins the conversation already in the reader's head, and gives them something useful they didn't have.** Agitating their pain isn't the goal. Each line should pull the reader into the next, the writer should be present ("we"), and there should be one easy ask. And it should be easy to read: warm, short, plain sentences a 10-year-old could follow.

## Setup (once per teammate)

- Python 3.9 or later. The scripts use only the standard library. Edge or Chrome is needed for the PDF.
- Your own TypeSafe API key, in an environment variable `TYPESAFE_API_KEY` or a local file containing `TYPESAFE_API_KEY=...`, passed with `--env <file>`. Never put it in campaign files, chat or shared folders.
- **Research tools:** the Exa plugin and the Firecrawl MCP server, both connected (`claude mcp list` shows ✔ Connected). If one is missing, say so and use what is available.
- **Campaign folder:** keep each campaign's files outside the skill folder, in one folder per campaign (for example `~/Downloads/campaigns/<campaign-name>/`): `campaign.json`, `research.json`, `research/downloads/` and the results.
- **No key?** Everything except the gate still works. Review the letters yourself against the rubric in `references/jev-gate.md`, and tell the user plainly that the Jev gate was not run.

## Workflow

Work through these in order. Show the user your reasoning at the checkpoints marked ◆. The account lead's judgement on angle and tone beats any score.

### 1. Brief ◆
Pin down: the audience (institution type, roles, country), the goal (open a brief, start a conversation, book a session), the tool (GoHighLevel by default), the assets available to give (briefs, one-pagers, checklists) and any evidence cleared for use. If a field session or client story is involved, confirm it's cleared and how it must be anonymised (`references/guardrails-and-delivery.md`).

### 2. Research the conversation in their head ◆
Always do this step, even when the user only asks to fix or analyse one email. Read `references/research.md` first. In short:

1. **Search deep with Exa and Firecrawl.** Look for what this audience is dealing with *this month*:
   - Kenyan regulators and official data (CBK, SASRA, IRA, RBA, CMA, ODPC, KBA).
   - Reports from research and advisory firms (McKinsey, BCG, Bain, PwC, Deloitte, EY, KPMG, Accenture, Oliver Wyman, Genesis, FSD Kenya, World Bank/IFC, GSMA, Y Combinator).
   - Serious media.
   - Public LinkedIn and X posts by leaders in the field, and the comments under them (the comments are where the pain is).

   Read the source before logging it.
2. **Gated reports:** never guess what's inside. Give the user the link, title, publisher and why it matters, and ask them to download it into `research/downloads/`. Read it when it arrives.
3. **Log every finding** in `research.json`: one claim each, with source, date, URL and the exact quote.
4. **Score relevance with Jev:**
   ```bash
   python scripts/score_context.py path/to/campaign.json path/to/research.json --env <key file> [--apply]
   ```
   KEEP findings become `allowed_facts` (`--apply`). The strongest pressures go into the persona's `current_pressures`. MAYBE findings are background only; DROP findings are not used.

The reader personas in `campaign.json` hold `current_pressures` (specific, dated, local) and `already_knows` (what it would be patronising to explain).

**New role, little time?** At minimum, write the new persona from the closest existing one. Add 3 to 5 scored KEEP facts specific to that role (their regulator's wording, a peer move, a practitioner complaint). Tell the user which facts are thin. Letters built only on facts written for another role come out generic.

◆ Before drafting, show the user:
- the top KEEP findings
- the social themes
- the gated-report download list
- 3 to 5 candidate angles, each a live dilemma plus a way forward we can genuinely offer, naming the two or three needs it meets (`references/five-needs.md`)

### 3. Draft the letters
Read `references/writing-the-letters.md` first; it has the anatomy, the voice, the cadence and what fails. In short:
- Open on their dilemma, in their words.
- Show both sides fairly, then take a stand.
- Give a concrete method.
- Make one ask that gives something.
- Close with a light, human line.
- **Meet two or three of the reader's five needs, truthfully** (Blair Warren): confirm a suspicion in the hook, justify a failure with a real outside cause, allay a fear with the method, encourage a dream in the give, and stand with them against a shared problem (never a person, institution, regulator or named vendor). See `references/five-needs.md`.
- Aim for 180 to 300 words, written as "we", signed "The team" unless the user names a sender.
- **Voice:** warm, plain, Hemingway style. Short sentences (average under 14 words), everyday words, active voice, few adverbs, one idea per sentence, reading grade 5 and never above 6. Check with `python scripts/readability.py campaign.json` and split every hard sentence before gating.

Write straight into `campaign.json` (schema: `references/campaign-schema.md`). If you start from the example, rewrite its `sequence` block too, or Kenya-specific rules print into your PDF. Keep a generic-pitch control letter (`CTRL-PITCH`) so you can see the gate discriminate.

### 4. Gate every letter
```bash
python scripts/judge.py path/to/campaign.json --env <key file> --tag v1
```
Decisions are PASS, BORDERLINE (near-misses within noise: rerun once before rewriting), REVISE and FAIL. The gate also measures readability: a reading grade above 6, or any very hard sentence, means REVISE. It reports which of the five needs each letter meets (the Needs column: D, F, A, S, E) and checks for manipulation; a manipulation score of 0.5 or more means REVISE. Fix every FAIL first (hard fails: sender-first, unsupported claim, credit content, framework leak, face threat, multiple asks). Then work the REVISE reasons, biggest lever first: insight, actionable, line_pull, patronising, then readability. Keep the ideas sharp while you shorten the sentences. After each edit, rerun just those letters (`--only J-C1,J-C2 --tag v2`) and compare:
```bash
python scripts/compare.py results_v1.csv results_v2.csv
```
`references/jev-gate.md` explains thresholds, noise (±0.04), the style-match gap, and a table of misfires with fixes. Don't chase a 0.02 miss, and don't trade insight for style.

### 5. Subject lines and pre-headers ◆
Read `references/subject-lines.md`. For each letter, write 3 or 4 true candidates across headline types (contradiction, news/date, how-to, benefit, not-this-but-this, origin), each paid off by the letter. Then:
```bash
python scripts/subject_lab.py path/to/campaign.json path/to/subject_candidates.json --env <key file>
```
Review the table with the user. The tie rule is built in; override a winner by editing `subject_lab_results.json`. Then `python scripts/subject_lab.py campaign.json --apply-saved` writes the winners in without paying for a second run. Re-gate the changed letters. If no subject is paid off, add one sentence to the letter rather than weakening the subject. Test a P.S. per track with a `-PS` variant letter; keep it only where it helps.

### 6. Sequence and delivery plan
In `sequence`, set the cadence, the attachment rule and the sending window. The default cadence is Days 1, 4, 8, 13 and 20, and Heads of Ops stop at 3. A 2 or 3 letter sequence uses Days 1, 4 and 8: insight, second idea, then the brief or tool. `references/guardrails-and-delivery.md` covers GHL routing, pre-headers, attachments, deliverability and the 20-contact test batch.

### 7. Package ◆
```bash
python scripts/build_pdf.py path/to/campaign.json       # branded PDF: cover, cadence, all subjects, one letter per page, checklist
python scripts/export_ghl.py path/to/campaign.json      # paste-ready CSV + Markdown with {{contact.*}} merge fields
```
Open the PDF and look at every page before calling it done: layout, merge fields, link placeholders. Send the PDF to the user.

### 8. Report honestly
Tell the user:
- the gate results (hard fails, the skip, forward and reply averages)
- what still misses and why
- that Jev's predictions are uncalibrated until the first 20-contact batch comes back

CEO replies are rare (0 to 6% predicted); forwards are the channel. So name the levers that matter beyond the copy: follow up with whoever received the forward, a verifiable client reference, and a named sender where appropriate.

## Guardrails (full list in `references/guardrails-and-delivery.md`)
- No credit or lending content.
- Never reveal the assessment's pillars, levels, scores or question numbers.
- No invented stories or results.
- Field evidence is anonymised and cleared.
- Never imply a named institution is behind.
- Persuade only with the truth: no invented fear, blame or suspicion, and no enemy that is a person, institution, regulator or named vendor.
- Re-check dated facts in the week you send.

## Files
| Path | What it's for |
|---|---|
| `scripts/score_context.py` | The relevance gate (Jev): scores each research finding per reader; `--apply` adds KEEP findings to `allowed_facts` |
| `scripts/judge.py` | The senior-reader gate (Jev), including readability → results CSV + report |
| `scripts/readability.py` | Hemingway-style readability check: grade, hard sentences, adverbs, passive |
| `scripts/subject_lab.py` | Inbox test for subject + pre-header candidates |
| `scripts/compare.py` | Before/after comparison of two gate runs |
| `scripts/build_pdf.py` | Branded, shareable PDF of the sequence |
| `scripts/export_ghl.py` | GHL-ready CSV and Markdown |
| `assets/style_profile.json` | The voice the gate scores against (warm, plain, Hemingway style) |
| `assets/style_profile_columnist.json` | The earlier columnist voice, kept for reference (`judge.py --style`) |
| `assets/logo.png` | Brand logo (add your own; not included) |
| `references/research.md` | Deep research: sources, search recipes, gated-report downloads, social, research.json, relevance gate |
| `references/five-needs.md` | Blair Warren's five needs: where each goes in a letter, the lines we never cross, test results |
| `references/writing-the-letters.md` | The standard, anatomy, voice, cadence, what fails |
| `references/subject-lines.md` | Headline types, what won and lost, pre-headers, P.S. |
| `references/jev-gate.md` | How the gate works and how to read it |
| `references/guardrails-and-delivery.md` | Content rules, GHL delivery, checklist |
| `references/campaign-schema.md` | The campaign.json format |
| `examples/kenya-fi-2026-09/` | The full worked campaign: campaign.json, subject candidates, final results, PDF, GHL export |

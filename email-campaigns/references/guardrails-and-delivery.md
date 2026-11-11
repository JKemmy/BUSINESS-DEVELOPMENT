# Guardrails, and getting the sequence out of the door

## Content rules (non-negotiable)

These exist because breaking any one of them either misrepresents the company or damages a client relationship. The gate checks the first two automatically; a person checks the rest.

1. **No credit, loans, lending, borrowers or repayment content.** This covers subjects, bodies and attachments. The company doesn't position in credit.
2. **Never reveal the AI Maturity Assessment's structure.** No pillars (or how many), levels, scores, weights or question numbers. The assessment is invisible scaffolding: use it to decide what to talk about, then write about the reader's situation. It is run as a facilitated session with a leadership team, so it's never "a link to take".
3. **No invented stories, results or clients.** Every factual claim needs a source and date in `allowed_facts`. If there is no client result, don't imply one.
4. **Field evidence is anonymised and cleared.** A real working session can appear as "one of Kenya's tier-one banks". Never name the institution or the people, and never give exact figures that identify them (such as a precise use-case count). Material marked confidential, and internal enablement stories, are not cleared for outreach unless the account owner says so.
5. **Never hint at a named institution's maturity.** Talk about the sector or "many banks", never "your bank is behind".
6. **Sender.** Letters go out as "The team" and are written as "we", not from named individuals, unless the account lead decides otherwise for a campaign.
7. **Time-sensitive facts expire.** Deadlines, grey-list status, peer figures, product names and licensing change. Re-check them in the week you send and update `allowed_facts`.
8. **API keys.** Each teammate uses their own TypeSafe key, in an environment variable or a local `.env` file outside any shared folder. Never put the key in `campaign.json`, the PDF, chat or a commit.

## GoHighLevel delivery

- **Plain-text letters**, not designed templates. They should look like a note from a peer.
- **Merge fields.** Campaign text uses `{first_name}` and `{company}`; `export_ghl.py` converts them to `{{contact.first_name}}` and `{{contact.company_name}}`. Check the contact records actually have those fields filled, or the greeting breaks.
- **Pre-header** goes in "Pre-Header (Preview Text)" for every letter.
- **Routing.** Route by title tag into tracks (CEO / Ops / IT / SACCO). Send `email-valid` contacts first, then `email-risky`, then `email-unverified`.
- **Sending window.** Tuesday to Thursday, 07:30 to 09:30 local time (EAT for Kenya), set explicitly in the workflow.
- **Attachments.** Attach the brief only on the "brief" letter, and only to contacts who opened an earlier email (a GHL condition). Everyone else gets "Reply to this email and we'll send it", with "(brief attached)" removed from the pre-header. Keep the file under 1 MB, as a PDF with a clean name (no underscores or version numbers). Watch bounces and spam complaints after the first batch, and switch back to reply-to-receive if either rises.
- **One-page tools** go by hosted link, and only one link per letter.
- **Later letters** (the tool delivery and the close) go only to contacts who haven't replied.
- **Test batch.** Send about 20 contacts first. Record opens, forwards (ask the team to notice forwarded replies) and replies, then compare with Jev's predictions before sending to the full list.

## Before-sending checklist

- [ ] Every letter passes all six hard-fail checks; any REVISE reasons are understood and accepted, not ignored.
- [ ] Subjects come from a subject-lab round, and every subject is paid off by its letter.
- [ ] Every letter has a pre-header, and the Day 8 branch variant has "(brief attached)" removed.
- [ ] No credit wording, no framework leakage, no named institutions beyond published figures.
- [ ] Time-sensitive facts re-checked this week.
- [ ] Link placeholders replaced with the hosted one-pagers, and contact details added to the one-pagers.
- [ ] The PDF is built, opened and checked page by page before it is shared.

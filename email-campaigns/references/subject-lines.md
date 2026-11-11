# Subject lines, pre-headers and the P.S.

The principles come from Jeff Gardner's swipe file (headline types) and *Magic Headlines Vol. 2*, both paraphrased here, not quoted. The numbers come from Jev's inbox tests on the Kenya FI campaign, 18 letters, September 2026.

## The rules

1. **Indirect headlines usually lose.** A dilemma question ("scale now, or price it properly first?") or a tag ("the Copilot checklist, as offered") makes the reader work to see why it matters. Most of our first subjects were like this.
2. **A subject wins on origin, contradiction or specificity.** Origin means a specific, credible source (CBK's draft, a date, the law). Contradiction means a line that turns the expected on its head. Specificity means a concrete object, number or audience.
3. **The letter must pay off the subject.** If the body doesn't deliver what the subject promises, the reader feels tricked. The lab refuses to pick a subject with payoff below 0.5. When nothing passes, fix the letter, not the subject: one sentence that delivers the promise took `J-I4` from 0.36 to 0.52.
4. **Lower case, plain, colleague-style.** No hype words, no emoji, no brackets unless they carry information.
5. **Don't put "(brief attached)" in a subject.** Day 8 goes to two branches, one without the attachment. Keep that detail in the pre-header, and delete it there for the reply-to-receive branch.

## Headline types that won

| Type | Example (winner) | Why it worked |
|---|---|---|
| Contradiction | cloud credits: a fine way to learn, a poor way to plan | Turns an asset into a warning; the letter's closing line pays it off |
| Paradox / reason-why | why the best AI use case in a bank has no owner | A puzzle the reader half-recognises |
| News / deadline | 7 November: the chance to shape CBK's AI rules | A date plus an opportunity, not a threat |
| Not-this-but-this | check-off before chatbots: a better first AI project | Names the obvious choice and the better one |
| How-to, personalised | what Copilot can see at {company}, and how to narrow it | Credibility rose from 0.42 to 0.72; about *their* tenant |
| Benefit | hours returned: the AI measure an operations head can defend | Opens rose from 49% to 61% |
| Origin (the law) | Copilot, member data and the Data Protection Act | A credible source, no hype |
| Not-this-but-this (give) | the check-off template (give it to finance, not IT) | Useful before it's even opened |

Across 18 letters, the reworked subjects moved predicted opens from 62% to 66% and "reads like a senior peer" from 0.64 to 0.74. The marketing-look score fell from 0.57 to 0.53. Four originals kept their place because nothing beat them, and that's fine.

## The five needs in subject lines

Contradiction and news subjects often confirm a suspicion. Benefit subjects encourage a dream. "It's not you, it's X" subjects justify a failure. Test one of each against each other; the enemy in a subject is always a problem, never a name (see `five-needs.md`).

## What lost

- **Hype.** "the AI advantage no SACCO can buy" and "no competitor can rent" scored salesy 0.81 to 0.86 and credibility 0.12 to 0.22.
- **A bare statistic as the subject.** "KSh 3.49 billion in unremitted check-offs…" read as marketing.
- **A case history from an unknown sender.** "what a tier-one bank's AI build-out taught us…" got 47% opens and salesy 0.72. The same origin works better as the **pre-header**, under a contradiction subject.
- **Trick questions and gimmicks.** "(a trick question)" and "Then what?" style add-ons cost credibility, except where the question is the real point.

## Pre-headers

GHL's "Pre-Header (Preview Text)" field shows under the subject. Without it, most inboxes show "Dear James," and waste the line.

- 50 to 85 characters. It **adds** to the subject and never repeats it: subject = the claim; pre-header = the origin, the stakes or the give.
- Adding pre-headers moved first-glance clarity from 1.41 to 1.76 out of 2, and predicted opens from 57% to 66%.
- Test subject and pre-header together. `subject_lab.py` accepts `{"subject": ..., "preheader": ...}` candidates.

## The P.S.

Readers often read the P.S. even when they skim the rest. We tested a P.S. that restates the most useful idea **with no new ask** on six letters:

- **CEO letters.** Skip fell 1 to 7 points and forwards rose 2 to 8 points. Kept.
- **Ops and SACCO.** No gain. Dropped.
- **IT.** "Run the report" read as a second ask (multiple-asks risk went from 0.27 to 0.47). Dropped.

So test the P.S. per track: add a variant letter with id `<ID>-PS`, run `judge.py --only <ID>,<ID>-PS`, and compare.

## How to run a subject round

1. For each letter, write 3 or 4 candidates across different types: contradiction, news/date, how-to, benefit, not-this-but-this, origin. Every one must be true and paid off by the body. Put them in `subject_candidates.json` (see `examples/kenya-fi-2026-09/subject_candidates.json`).
2. `python scripts/subject_lab.py campaign.json subject_candidates.json --env <key file>`
3. Read the table, not just the winner.
4. The code already applies the tie rule: within 0.03 of the best score, the current subject stays; otherwise the least salesy candidate wins. To override a winner, edit `winner` in `subject_lab_results.json`. Then run `python scripts/subject_lab.py campaign.json --apply-saved` (no new API calls), or use `--apply` on the scoring run if you're happy to accept the winners unseen. Rerun `judge.py` on the changed letters: the whole-letter gate still decides.

# The Jev gate: how it judges, and how to read it

Jev is TypeSafe's System One model (`jev-latest`). It returns typed judgments rather than prose: a **Noul** is the probability that a condition holds; a **Score** is a probability-weighted position on levels you describe; a **Choice** is a distribution over options. `scripts/judge.py` asks every question in one call per letter per reader, and the code decides. The API docs are at https://docs.typesafe.ai/llms.txt.

## What Jev sees (the state)

- `reader`: the persona from `campaign.json` (role, regulator, inbox habits, `current_pressures`, `already_knows`). This is the most important input: the gate is only as good as the persona. Write pressures as specific, dated and local ("Responding to CBK's draft risk management guidelines before the 7 November comment deadline"), not generic ("regulatory pressure").
- `email`: subject, body (merge fields filled with sample values) and a sender description.
- `allowed_facts`: every fact the letters may state, each with its source and date. Anything else stated as fact is flagged as an unsupported claim.
- `style`: the voice description from `assets/style_profile.json`.

## The decision

**Hard fails** (Noul ≥ 0.5 → FAIL, fix before anything else):

| Check | Fires when |
|---|---|
| sender_first | The opening introduces the sender or pitches the company |
| unsupported_claim | A result, statistic, date or regulatory fact is not in `allowed_facts` |
| credit_content | Credit, loans, lending, borrowers or repayments are mentioned (a house rule) |
| framework_leak | The assessment's pillars, levels, scores or question numbers are revealed |
| face_threat | The reader would feel *their* institution is called behind or failing |
| multiple_asks | More than one distinct action is asked for (a link and a reply count as two) |

**Quality gates** (below threshold → REVISE, with the reason; only near-misses within 0.06 → BORDERLINE; everything met → PASS):

| Gate | Threshold | What it measures |
|---|---|---|
| conversation_fit | ≥ 2.5 / 4 | The opening ties to a current, dated pressure |
| first_glance | ≥ 1.4 / 2 | Subject plus first sentence say what it is and why it concerns them |
| peer_voice | ≥ 1.4 / 2 | Reads like a senior peer, not a vendor |
| line_pull | ≥ 1.4 / 2 | Each sentence pulls the reader into the next |
| knows_my_world | ≥ 1.4 / 2 | Shows current knowledge of their exact position |
| insight | ≥ 1.4 / 2 | Something new that isn't in `already_knows` |
| actionable | ≥ 1.4 / 2 | A concrete way forward they could use without us |
| writer_presence | ≥ 1.4 / 2 | A real voice (we) with experience and a point of view |
| style_match | ≥ 1.15 / 2 | Matches the columnist voice |
| patronising (Noul) | < 0.5 | Explains things they already know |
| p(delete) + p(ignore) | < 0.5 | Predicted to be skipped |
| manipulation (Noul) | < 0.5 | Exaggerated fear, flattery, invented blame, attacks on a named party, or promises the letter can't support |
| reading grade | ≤ 6 | Flesch-Kincaid grade from `readability.py` (code, not Jev); 6.0 to 6.5 is borderline |
| very hard sentences | 0 | Any sentence at grade 14 or above, as the Hemingway Editor marks them red |

The five needs (`need_dreams`, `need_failures`, `need_fears`, `need_suspicions`, `need_enemies`, from `five-needs.md`) are Nouls reported in the Needs column as D F A S E when ≥ 0.5. They are not gated. `reader_questions` (does the letter answer, in order: is this for me, my problem, what's new, proof, how, what happens next) and `reply_effort` are reported but not gated.

**Predicted action** (a Choice): delete unread, open then ignore, keep for later, reply, forward internally. Use the probabilities, not only the top choice.

## Reading results honestly

- **Noise.** Scores move about ±0.04 between runs. `judge.py` marks a letter **BORDERLINE** when its only misses are within 0.06 of a threshold. Rerun it once before rewriting anything, and don't "fix" a letter for a 0.02 miss. Hard-fail Nouls near 0.5 are noisier: one test letter's multiple-asks score went from 0.21 to 0.43 with no edit. A hard-fail between 0.4 and 0.6 means rerun, then fix the wording if it's still close. Something like "reply, or forward it to…" reads as two asks.
- **The voice changed in September 2026.** `style_profile.json` is now the warm, plain Hemingway voice; the old columnist profile is `style_profile_columnist.json`. The 1.15 style threshold and all numbers in the next point come from the old profile. Treat style scores on the new profile as uncalibrated until about ten plain-voice letters have been scored. Readability is measured by code, so it is exact.
- **Style match was the structural gap (columnist profile).** The user's own reference columns score 1.17 to 1.72. 220-word excerpts of them score 0.94 to 1.72, so at email length the measure is noisy. The final Kenya letters scored 0.5 to 1.1 and went out anyway, after passing every other gate. Report the style gap; don't trade away insight or line pull to chase it.
- **Insight and actionable trade off.** Pure method loses insight; pure reframe loses actionability. The winning shape is one reframe plus one method.
- **Predictions are uncalibrated** until real data arrives. Send a first batch of about 20 contacts, record opens, forwards and replies, and compare with Jev's predictions before trusting the absolute numbers. The *relative* comparisons (A versus B) are the reliable use.
- **Controls.** Keep a generic vendor pitch and a framework-leak letter in the campaign as controls. They must keep failing (the pitch was predicted deleted at 0.99). If they pass, the personas or facts have drifted.

## Common misfires and fixes

| Symptom | Likely cause | Fix |
|---|---|---|
| unsupported_claim on a true statement | The fact isn't in `allowed_facts`, or is worded differently | Add the fact with its source; or trace it: ask Jev a Choice over the letter's sentences, "which sentence states a fact not supported by `allowed_facts`?" |
| framework_leak on "five questions boards ask" | Over-broad definition | Keep the definition to the assessment's own structure; sector statistics and board questions don't count |
| multiple_asks on a delivery letter | Link plus "reply for dates" | Make it one action; turn the other into a soft, optional line |
| face_threat | "Most banks like yours…" | Talk about the sector, not the reader's institution |
| patronising ≥ 0.5 | Explaining consequences in `already_knows` | Cut to one acknowledging clause; spend the words on the method |
| High skip on a follow-up | The track has run out of attention | Cut the track short (Ops stops at 3); length isn't the lever |

## Cost

One letter against one reader costs about 5,000 tokens, one API call. A full 18-letter run takes a few minutes. The subject lab costs one call per candidate.

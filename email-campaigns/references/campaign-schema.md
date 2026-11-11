# campaign.json

One file holds a campaign: who it's for, what may be claimed, the letters and the send plan. Every script reads it. Copy `examples/kenya-fi-2026-09/campaign.json` and edit it; that's faster than starting blank.

```json
{
  "name": "kenya-fi-2026-09",                       // used for output file names
  "sender_display": "The team",     // what the inbox shows as From
  "sender_description": "Your company, writing as a team (\"we\")",

  "allowed_facts": [                                 // every fact a letter may state, with source + date
    "CBK released Draft Risk Management Guidelines, 2026 on 10 September 2026 ... (Vellum, 19 Sept 2026)."
  ],

  "readers": {
    "bank_ceo": {
      "role": "Chief Executive Officer of a tier-one commercial bank in Kenya",
      "regulator": "Central Bank of Kenya (CBK)",
      "inbox": "Receives hundreds of emails a day, triages on a phone ...",
      "current_pressures": ["specific, dated pressures this reader is dealing with this month"],
      "already_knows": ["things it would be patronising to explain"],
      "sample_company": "Imara Bank"                 // fictional; fills {company} for the gate only
    }
  },

  "emails": [
    {
      "id": "J-C1",
      "readers": ["bank_ceo"],                       // the gate judges the letter against each listed reader
      "subject": "cloud credits: a fine way to learn, a poor way to plan",
      "preheader": "What one tier-one bank's AI build-out taught us about cloud credits",
      "body": "Dear {first_name},\n\n...\n\nWarm regards,\nThe team"
    }
  ],

  "sequence": {                                      // only needed for build_pdf.py / export_ghl.py ordering
    "kicker": "Outreach sequence · Kenya financial institutions",
    "title": "From AI theory<br>to implementation",
    "lede": "One-paragraph description for the cover.",
    "date": "24 September 2026", "tool": "GoHighLevel", "days_span": 20,
    "footer": "Kenya FI email sequence",
    "overview_title": "Four tracks, one conversation",
    "links": {"J-C4": "One-page AI cost model"},     // replaces [placeholder] text in that letter's body
    "tracks": [
      {"name": "CEO / Managing Director", "audience": "Banks and microfinance banks",
       "letters": [{"day": "Day 1", "id": "J-C1", "role": "Opening letter", "note": "optional HTML note shown above the letter"}]}
    ],
    "rules": ["<b>When:</b> ..."],                   // HTML allowed
    "checklist": ["..."]
  }
}
```

(The comments above are explanation only. Real JSON can't contain comments.)

**Conventions**
- Merge fields in text are `{first_name}` and `{company}`, nothing else. Other braces are fine.
- Paragraphs are separated by a blank line (`\n\n`). A final paragraph starting "P.S." is styled as a P.S. in the PDF.
- Letter ids: a campaign letter, a track letter and a number, such as `J-C1`. Track letters used so far: `C` bank CEO, `O` Ops, `I` IT, `B` SACCO CEO. Pick a new unambiguous one for a new role (`R` risk, `F` finance, `P` pensions). Test variants take a suffix, such as `J-C1-PS`.
- **Copying the example?** Rewrite `sequence.rules`, `sequence.checklist`, `sequence.links`, each letter's `note`, `days_span` and the cover text too. They describe the Kenya five-touch campaign and will print into your PDF otherwise.
- Keep controls (a generic pitch, a framework-leak letter) in `emails` with ids starting `CTRL-`, and leave them out of `sequence.tracks`.

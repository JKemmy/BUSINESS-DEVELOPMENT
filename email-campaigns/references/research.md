# Research: the conversation in their head

Every letter starts from research. The goal is to know what this reader is hearing, reading and arguing about *this month*, from the sources they respect, and to bring them one thing they don't have yet. This step runs before any drafting, every time.

## Contents
1. Tools
2. Where to look
3. How to search
4. Gated reports: the download list
5. Social: what leaders and practitioners are saying
6. Logging findings (research.json)
7. The relevance gate (Jev)
8. Checkpoint with the user

## 1. Tools

- **Exa** (MCP plugin): web search, including its people, company and research-paper search where available. Use it to find reports, articles and public LinkedIn and X posts.
- **Firecrawl** (MCP server): scrape a page or PDF into clean text, search, map a site's pages, extract structured data. Use it to read what Exa finds, and to map a publisher's insights pages.
- If either is missing or not connected, say so, and fall back to the other or to built-in web search. Never pretend a search was done.

## 2. Where to look

Aim for at least one source from each of the first three tiers. Kenya and East Africa first, then Africa, then global.

**Tier 1a · Regulators and official data (primary facts).** Central Bank of Kenya (CBK, including its surveys, circulars, draft guidelines and speeches), SASRA (SACCOs), Insurance Regulatory Authority, Retirement Benefits Authority, Capital Markets Authority, the Office of the Data Protection Commissioner, National Treasury, KNBS, Kenya Bankers Association, FATF.

**Tier 1b · Research and advisory firms.** McKinsey (including McKinsey Global Institute and its banking reviews), BCG, Bain, PwC (including PwC Kenya), Deloitte (including Deloitte East Africa), EY, KPMG (including KPMG East Africa), Accenture, Oliver Wyman, Genesis Analytics. Development and industry bodies: FSD Kenya, FSD Africa, World Bank and IFC, IMF, AfDB, GSMA, Mastercard Foundation, Alliance for Financial Inclusion. Startup view: Y Combinator (essays, Requests for Startups, talks) and YC-backed African fintechs.

**Tier 2 · Serious media.** Business Daily, Nation, The Star, The Kenyan Wall Street, Capital FM Business, TechCabal, Techpoint Africa, Rest of World, Reuters, Bloomberg, FT.

**Tier 3 · Social.** Public LinkedIn and X posts by named leaders (regulators, bank and SACCO CEOs, KBA, heads of risk, fraud, IT and operations, fintech founders, partners at the firms above) and the comments under them.

Vendor marketing (a fraud-tool maker's own blog) is background at most. It scores low on authority and must never be a letter's only evidence.

## 3. How to search

For each campaign topic, run searches like these (swap in the topic and the reader's role):

- `<topic> Kenya 2026` · `<topic> East Africa banks` · `<topic> Africa financial services report`
- `<topic> site:mckinsey.com` (and the same for bcg.com, bain.com, pwc.com, deloitte.com, ey.com, kpmg.com)
- `CBK <topic>` · `centralbank.go.ke <topic>` · `SASRA <topic>`
- `<role> Kenya <topic>` on LinkedIn · `<topic> Kenya` on X, last 90 days
- Map the insights or publications page of each Tier 1b firm with Firecrawl, then scan for titles that match the topic.

Freshness: prefer the last 3 months for news and posts, and the last 24 months for reports. Note anything older as old.

Read before you log. Scrape the page or PDF and find the exact sentence that supports each finding. A headline or a search snippet is not enough.

## 4. Gated reports: the download list

Many consultancy reports sit behind a form or a paywall. Don't guess what's inside, and never cite a gated report you haven't read.

1. Log the report in `research.json` with `"read": "none"`, `"gated": true`, the landing-page URL, and a `why` line saying what we hope to learn from it.
2. Anything the public landing page itself states (the summary, key numbers shown on the page) may be logged as a separate finding with `"read": "summary"`.
3. Give the user the download list (it's also written to `context_report.md` under "To download"): title, publisher, date, link, and why it matters. Ask them to save the files into the campaign's `research/downloads/` folder.
4. When the files arrive, read them, log the findings with `"read": "full"`, and rerun the relevance gate.

## 5. Social: what leaders and practitioners are saying

- Search public posts only. Record the platform, the person's name and role, the date, the URL and their exact words.
- The comments are where the pain is. Record recurring themes ("practitioners say alert queues are drowning small fraud teams") with two or three example links.
- In a letter, a named public leader's public statement may be quoted with credit. Comment-thread themes are described, never attributed to a named individual.
- LinkedIn often blocks scraping. Use Exa's results and snippets, open the post where possible, and mark `"read": "post"`.

## 6. Logging findings (research.json)

Keep one file per campaign, next to `campaign.json`:

```json
{
  "topic": "What this email is about, and who it's for",
  "findings": [
    {
      "id": "R1",
      "type": "regulator | report | news | social | data",
      "publisher": "Central Bank of Kenya",
      "title": "Draft Risk Management Guidelines, 2026",
      "date": "2026-09-10",
      "url": "https://...",
      "read": "full | summary | post | none",
      "gated": false,
      "claim": "One specific, checkable statement, in plain words.",
      "quote": "The exact words from the source that support the claim.",
      "why": "Optional: why it matters for this reader (required for gated, unread reports).",
      "need": "Optional: which of the five needs it can serve: dreams, failures, fears, suspicions or enemies (references/five-needs.md)."
    }
  ]
}
```

Rules:
- **One claim per finding.** Split bundled facts: the gate scores a bundle lower.
- **Cite the primary source.** If a news story reports what CBK said, find CBK's own document. A second-hand report is scored as less usable.
- Always fill `quote` when the source has been read.
- Tag `need` where it fits. Practitioners' comments are the richest source of suspicions and enemies; leaders' speeches and firm reports show dreams; regulators' deadlines show fears.

## 7. The relevance gate (Jev)

```bash
python scripts/score_context.py path/to/campaign.json path/to/research.json --env <key file>
```

Jev scores each finding against each reader in `campaign.json`:

| Measure | What it asks |
|---|---|
| relevance (0–2) | Is it about this reader's current pressures and this email's topic? |
| newness (0–2) | Is it news to someone in this role, beyond `already_knows`? |
| authority (0–2) | Would the reader respect the source? |
| currency (0–2) | Is it recent, or about a date still ahead? |
| usable_fact (Noul) | Is it one specific claim a letter could state, credited, without overstating? |
| rule_risk (Noul) | Would using it break a house rule (credit, face threat, uncleared story)? |

The code decides:
- **KEEP**: relevance ≥ 1.2, weighted score ≥ 0.6, usable, no rule risk.
- **MAYBE**: useful background, or a weaker score.
- **DROP**: irrelevant, stale, or rule risk.

Then:
- `--apply` adds KEEP findings to `allowed_facts`, each credited with its source and date.
- Move the strongest pressures into the persona's `current_pressures` by hand.
- Use MAYBE findings only as background for choosing the angle.

Jev can't open links, so checking that a source says what we claim is our job, done when we read it.

## 8. Checkpoint with the user ◆

Before proposing angles, show the user:
- the top KEEP findings (source, date, claim)
- the conversation themes from social
- the download list of gated reports
- which facts are thin

Then propose 3 to 5 angles, each built on KEEP findings. Re-check every dated fact in the week the letters are sent.

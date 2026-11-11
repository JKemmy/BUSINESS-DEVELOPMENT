---
name: gtm-strategy
description: Run a go-to-market strategy pass for your company — studies the Obsidian vault (past proposals, ICP, sales skills) for context, researches competitors and market trends (analyst reports, competitor websites, public LinkedIn presence), generates a lead list via Apify (LinkedIn decision-makers at target accounts), and produces a positioning strategy with concrete action items, all written back into the vault. Use when the user asks for GTM strategy, competitor research, market analysis, positioning, lead generation/lead lists, or "who else is competing for this deal".
---

# GTM Strategy Agent (vault study → competitor/market research → Apify lead gen → positioning)

You are running a go-to-market strategy pass for **your company** (describe its offer, delivery model and target market
here, or read them from the vault). The user works out of an Obsidian
vault reachable via the `mcp__obsidian-work__*` tools.

**Apify token check (do this before Step 4, not before):** Step 4 (lead generation) needs
`~/.claude/skills/gtm-strategy/.env` to exist, containing a line `APIFY_API_TOKEN=...`. Check with
`test -f ~/.claude/skills/gtm-strategy/.env` — never `cat`/read the file's contents (it's a secret; you only
need to know it exists). If it's missing when you reach Step 4, tell the user how to create it (see Step 4) and
skip lead generation for this run rather than blocking the rest of the pass — vault study, competitor/market
research, and positioning don't depend on it.

## 0. Get the target

If the user's invocation already names a segment, deal, or competitor set (e.g. "/gtm-strategy <named bank>",
"/gtm-strategy DevSecOps for Nigerian banks"), use that as the research target. If it's bare (just
"/gtm-strategy" or "run GTM strategy"), ask one short question before doing heavy research: which
segment/deal/geography is this pass for right now? Don't guess a target silently — a competitor set for "Tier 1
Kenyan banks" is very different from one for "mid-tier Nigerian banks" or "a specific named prospect."

## 1. Vault study

Pull context before researching outward. Use the Obsidian MCP tools, not guesses:

- `mcp__obsidian-work__read_note` on `wiki/index.md` and `wiki/log.md` for the current map of the vault.
- `mcp__obsidian-work__search_notes` and `read_multiple_notes` across `raw/proposals/` for past proposals —
  extract: service lines offered, deal structure/pricing model, stated differentiators (e.g. "Why us"
  sections), client tier/geography, and any win/loss signal already recorded.
- Skim (don't dump wholesale) the `skills/` folder for anything directly relevant to this pass —
  `competitive-positioning`, `competitor-mention-handling`, `ideal-customer-profile-matching`,
  `win-loss-reason-extraction` are the likely useful ones. This is a generic 122-skill sales library, not
  company-specific — treat it as a reference framework, not a source of facts about your company.
- Note explicitly, in your own scratch reasoning, what the company's current stated ICP and differentiators are —
  you'll need this to judge whitespace later.

If the vault has no prior proposal touching this segment, say so in the output rather than inventing a history.

## 2. Competitor & market research

No Apify in v1 — use `WebSearch`/`WebFetch` directly. Cover three tracks; for more than ~4 competitors, fan a
batch out via parallel `Agent` (general-purpose or Explore) calls instead of doing it all serially:

**a) Competitor set.** Identify who actually competes for this kind of engagement in this market — global SIs
(Accenture, Deloitte, IBM, Capgemini), regional/African players, and boutique DevSecOps or banking-tech
consultancies operating in the named geography. For each: what they offer, how they position it (site copy,
case studies), delivery model (staff-aug vs. squad vs. project), and any public pricing/engagement-model signal.

**b) Public LinkedIn presence.** `WebSearch`/`WebFetch` public LinkedIn company pages and public posts only —
company size/headcount signal, recent hires (e.g. DevSecOps leads at target banks — decision-maker signal),
content themes competitors are pushing. Do not attempt authenticated scraping or login; if a page is
paywalled/login-gated, note the gap rather than working around it.

**c) Analyst/market reports.** Search for relevant McKinsey, BCG, and adjacent (Deloitte, Gartner if relevant)
public reports on African/Sub-Saharan banking digital transformation, DevSecOps/platform engineering maturity,
or fintech infrastructure spend. Pull the specific stats and trend lines that bear on this segment — not a
generic "digital transformation is important" summary. Cite report name/year/publisher for each claim you use.

Keep a running source list (name, URL, one-line why-it-matters) — it goes in the output note.

## 3. Synthesize: positioning + action items

Write the synthesis against the company's actual stated strengths from Step 1 — don't propose a generic positioning that ignores what they already claim.

Produce:

1. **Competitive landscape** — who's actually in the deal, their likely angle, where the company is weaker
   (e.g. brand recognition vs. global SIs) and where it's stronger (e.g. depth of banking-specific delivery,
   speed, cost structure).
2. **Market context** — 3–5 sharp, sourced trend points from the analyst research that a prospect-facing
   argument can actually use.
3. **Positioning recommendation** — the specific angle to lead with for *this* segment/deal, and the angle(s)
   to avoid or de-emphasize because a competitor owns them more credibly.
4. **Action items** — concrete and assignable, not aspirational. E.g.: proposal language to add/cut, a case
   study to write up, a discovery-call question to insert, a named account/contact to pursue, a content piece
   to publish. Each item should be doable without further research.

Push back in the synthesis if the vault's existing proposal language doesn't hold up against what the research
actually shows (e.g. a claimed differentiator that three competitors also claim identically) — the point of this
pass is to sharpen positioning, not rubber-stamp what's already written.

## 4. Lead generation (Apify)

Skip this step entirely (note the skip in the output, don't fake data) if
`~/.claude/skills/gtm-strategy/.env` doesn't exist. Otherwise:

```bash
set -a; source ~/.claude/skills/gtm-strategy/.env; set +a   # loads APIFY_API_TOKEN, never print it
```

**Derive the ICP query from Steps 1 & 3**, not from scratch: target roles are the buying/technical-champion
roles implied by the positioning (for example, for a DevSecOps service, typically CISO / Head of
Cybersecurity, Head/Director of Engineering, CTO, Head of Platform/DevOps, Head of Digital Banking); target
companies are the named accounts in scope for this pass (the segment from Step 0 — e.g. a specific bank, or the
Tier-1 bank set for a geography).

**Actors** (both no-login/no-cookie, pay-per-result — confirm current pricing on the actor page before a large
run, since Apify pricing changes):

1. **`harvestapi/linkedin-company-employees`** — use when you have specific target companies (named accounts).
   Input: `{"companies": ["<linkedin company URL>", ...], "jobTitles": ["<role>", ...], "profileScraperMode": "Short ($4 per 1k)", "maxItems": 20}`.
   `profileScraperMode` must be the *exact* label string the actor expects (verified 2026-08-22):
   `"Short ($4 per 1k)"`, `"Full ($8 per 1k)"`, or `"Full + email search ($12 per 1k)"` — a plain `"short"` gets
   rejected with a 400. Always start with Short; only use Full/Full+email if the user explicitly asks for
   enriched/email data (it costs more per profile). Title matching is fuzzy/OR-based, not a strict role
   filter — expect some noise (e.g. a relationship manager whose title happens to contain a matched word) and
   flag low-confidence matches in the output rather than silently dropping or silently trusting them.
2. **`harvestapi/linkedin-profile-search`** — use for a broader sweep when there's no fixed company list yet
   (e.g. "AI decision-makers at Kenyan banks" generally). Input:
   `{"currentJobTitles": ["<role>", ...], "locations": ["<country>", ...], "profileScraperMode": "Short", "maxItems": 100+}`.
   Note this actor's `profileScraperMode` enum has **no price suffix** (`"Short"` / `"Full"` /
   `"Full + email search"`) — different from `linkedin-company-employees`'s enum, which does. Verified
   2026-08-22. ≈ $0.10 per search page in Short mode. This actor has no reliable company/employer filter for a
   country-wide sweep — it matches on title + location only, so results span every industry, not just banks.
   **Always post-filter** the returned `currentPositions[].companyName` against a real list of banks in the
   target country (pull that list via `WebSearch` first) before writing anything to the vault as a "lead" —
   don't present unfiltered fuzzy-match results as a clean list. Expect low precision without company
   scoping — a 2026-08-22 test run returned ~16% exact-target-bank hits (36% counting adjacent financial
   institutions — microfinance banks, DFIs, asset managers) out of 25 raw results; most noise was
   non-financial companies whose employee happened to hold a matching title.

   **Operational quirks observed 2026-08-22 (untested whether these are permanent actor behavior or transient
   rate-limiting — re-verify before relying on either):**
   - `locations` with a **single** country returned 0 results every time; the same query with **all 4 target
     countries in one `locations` array** returned real results. Always pass the full target-country list
     together, not one call per country.
   - `maxItems`, `takePages`, and `page` had no effect on result count (silently ignored or returned 0) —
     every successful call capped at ~25 items (one page) regardless. Getting broader coverage means varying
     the query shape (different `currentJobTitles` subsets) across separate calls, not paginating the same
     query.
   - Only the *first* call in a short burst succeeded — every subsequent call in the same session, including
     ones with different title lists, returned an empty array. Likely rate-limiting on the underlying
     LinkedIn-search session. Space out multiple `linkedin-profile-search` calls (pause between them, or run
     them in separate skill invocations) rather than firing several in immediate succession.

Call via the synchronous REST endpoint so there's no run-polling logic to write:

```bash
curl -s -X POST \
  "https://api.apify.com/v2/acts/harvestapi~linkedin-company-employees/run-sync-get-dataset-items?timeout=120" \
  -H "Authorization: Bearer $APIFY_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"companies": ["https://www.linkedin.com/company/<company-slug>/"], "jobTitles": ["CISO","Head of Engineering","Head of Digital"], "profileScraperMode": "short", "maxItems": 20}'
```

(Actor slug in a URL path uses `~` in place of `/` — e.g. `harvestapi/linkedin-profile-search` becomes
`harvestapi~linkedin-profile-search`.)

**Cost guardrail:** keep `maxItems` small (≤20–30) per call by default, short mode only, and tell the user the
approximate cost before running anything larger or switching to full/email mode — don't scale up silently.

**Dedupe and write results.** Before writing, check whether `raw/leads/` already has a note covering this
segment (`mcp__obsidian-work__search_notes`) and skip any lead whose LinkedIn profile URL already appears there.
Write new leads to `raw/leads/<slug-of-target>-<YYYY-MM-DD>.md`:

```yaml
type: lead-list
segment: <target from Step 0>
date: <today>
source_actor: harvestapi/linkedin-company-employees
status: raw
```

One row per lead — Name, Title, Company, LinkedIn URL, Location, why it matches the ICP (role/seniority
fit) — plus a one-line note on any account with zero matches (a real finding, not a failure to hide).

## 5. Write the result into the vault

Create the note at `wiki/gtm/gtm-<slug-of-target>-<YYYY-MM-DD>.md` (use `mcp__obsidian-work__write_note`; create
the `wiki/gtm/` folder implicitly by writing into it). Frontmatter, matching the vault's existing style (see
`raw/proposals/*` for the pattern):

```yaml
type: gtm-strategy
segment: <the target from step 0>
date: <today, YYYY-MM-DD>
status: draft
sources: <count> analyst/competitor sources
```

Body sections: Competitive Landscape, Market Context, Positioning Recommendation, Action Items, Sources — and,
if Step 4 ran, a **Leads** section summarizing counts per account/role with a link to the `raw/leads/` note
(don't duplicate the full lead table into the strategy note). Then:

- If `wiki/gtm/index.md` doesn't exist yet, create it as a running list of GTM passes (date, segment, one-line
  headline finding), same spirit as `wiki/index.md`.
- Append one line to `wiki/log.md` under today's date, following its existing append-only convention (see
  existing entries for the exact style) — do not rewrite or reorder prior log entries. If Step 4 ran, log the
  lead count and actor(s) used too.
- Use `mcp__obsidian-work__wiki_link` to link the new note from `wiki/index.md`'s table of contents.

Tell the user directly (in chat, not just in the note) the headline positioning call, top 2-3 action items, and
(if run) how many leads were found and at which accounts — don't make them open the vault to get the answer.

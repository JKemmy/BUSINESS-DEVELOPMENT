---
name: list-builder-explee
version: 1.0.0
description: Prospect list builder. Finds target companies and decision-makers with Exa and Apify, enriches and de-duplicates them, and hands qualified contacts to Explee for outreach. Replaces list-builder-apollo; no Apollo account is used. Use for "build a prospect list", "find leads", "who should we target", "lead list for [niche/geo]".
---

# list-builder-explee

Local replacement for Bingley's `list-builder-apollo`. Same job (a ranked, verified prospect list in the Bingley
workbook format), different stack. Never call Apollo.

## Stack (all in the parent `lead generation skill/` folder)

| Step | Tool | File |
|---|---|---|
| Find companies / lookalikes | Exa search, `find_similar` | `exa_client.py` |
| Find decision-makers at a company | Apify LinkedIn actor (one company per run) | `apify_client.py` |
| One-command runner + de-dup | `prospect_discovery.py` | writes `prospects.csv` |
| Email lookup / enrichment | Explee `enrich_email`, `search_people` | `explee_client.py` |
| Outreach and hot-lead intake | Explee campaigns, then `sync_worker.py` | `explee_client.py`, `sync_worker.py` |

## Flow

1. **Brief.** Read `sales-os-profile.json` if the AI sales brain exists. Otherwise ask niche, geography, buyer titles, and any exclusions.
2. **Companies.** `python prospect_discovery.py exa "<niche> in <geo>" --n 20`. Review the list with the user.
3. **People.** For each approved company use its exact LinkedIn company slug:
   `python prospect_discovery.py apify https://www.linkedin.com/company/<slug>/ --titles "Compliance OR Risk,Fraud" --n 10`.
   An empty result usually means a wrong slug. Resolve it first, do not retry blindly.
4. **Emails.** Enrich with Explee `enrich_email(first, last, domain)`. No email = drop the row (reason `no email`).
5. **Filter and score.** Enforce the requested titles, drop duplicates against `prospects.csv` and `hot_leads_crm.csv`,
   record each drop with a reason.
6. **Write the workbook** to the spec in `references/format-spec.md` (`Prospects_[Niche]_MASTER.xlsx`). Set the
   `Source` column to `Exa`, `Apify`, `Explee` or a combination instead of the Apollo values, and read "Verified email
   from Apollo" in that spec as "email found via Explee". `company-researcher` reads this file directly.
7. **Hand off.** Offer: research the companies (`company-researcher`), draft emails (`cold-email-builder`), then load
   into an Explee campaign. Nothing is sent without the user's go-ahead.

## Guardrails

- Apify actors bill per run or per item. State the expected volume before a large pull. The client raises on a run limit instead of returning empty lists.
- Explee people search and email enrichment endpoints in `explee_client.py` are wired but not yet verified against a live account. Run one small call and show the user the result before batching.
- Real people's data: keep it in this folder and the CRM files. Do not paste lists into third-party tools.

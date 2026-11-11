---
name: lead-generation
description: Run the lead generation stack: find companies (Exa), find decision-makers (Apify LinkedIn), enrich and send via Explee, score replies with SubQ, and sync hot leads to the local CRM. Use for "find leads", "pull Explee leads", "hot leads", "sync leads", "prospect list for [niche]", "how are the campaigns doing".
---

# Lead generation

Working folder (scripts, config, data): `<your lead generation folder>/`. Run everything from there.
`config.json` holds the API keys. Never print keys or passwords.

## Commands

| Task | Command |
|---|---|
| Find companies | `python3 prospect_discovery.py exa "<query>" --n 10` |
| Find decision-makers | `python3 prospect_discovery.py apify https://www.linkedin.com/company/<slug>/ --titles "Compliance OR Risk" --n 10` |
| Sync hot leads (Explee, then SubQ, then CRM) | `python3 sync_worker.py` |
| Explee campaigns and inbox | `ExpleeClient.get_campaigns(<project_id>)`, `/autogtm/campaigns/<id>/inbox` (paginate with `offset`, `limit`) |

Outputs: `prospects.csv` (discovery), `hot_leads_crm.csv` / `.jsonl` (hot replies), `explee_all_leads.json` (full pull).

## Known behaviour

- **Explee** project `<project_id>` (your sending domain). The inbox returns names and emails only for contacts who replied.
  `enrich_email` returns 402 when the balance is empty.
- **Apify** uses `apimaestro/linkedin-company-employees-scraper-no-cookies`, one company per run. Empty results usually mean a wrong
  LinkedIn slug . The client raises on run-limit errors.
- **Exa** key goes in `config.json` `exa.api_key`.
- `domain_outreach_engine.py` needs the `domain_smtp` / `domain_imap` blocks, which are currently absent from `config.json`.

## Rules

- Never send an email or start a campaign without the user's explicit go-ahead.
- State expected Apify volume before a large pull.

## Related skills

`sales-brain-setup`, `list-builder-explee`, `company-researcher`, `cold-email-builder`, `sales-advisory-board`, `sales-control-panel`
(Bingley sales skills, aligned to Explee with no Apollo).

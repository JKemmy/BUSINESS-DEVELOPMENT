r"""Context relevance gate: Jev (TypeSafe System One) scores each research finding against each reader
before it may be used in a letter. Code decides KEEP / MAYBE / DROP.

Standard library only. Same key rules as judge.py.

  python score_context.py campaign.json research.json --env <key file>
  python score_context.py campaign.json research.json --readers bank_fraud_head
  python score_context.py campaign.json research.json --apply     # also add KEEP findings to allowed_facts
  python score_context.py campaign.json research.json --dry-run   # print the state and questions for the first finding

Writes context_scores.csv and context_report.md next to research.json. The research.json format is in
references/research.md. Findings marked "read": "none" (a gated report nobody has read yet) are not scored:
they are listed under "to download" so the user can fetch them.
"""
import argparse
import csv
import datetime
import json
import sys
from pathlib import Path

from judge import load_key, system_one

KEEP_RELEVANCE = 1.2   # relevance, 0-2
KEEP_SCORE = 0.6       # weighted score, 0-1
MAYBE_SCORE = 0.45
HARD_P = 0.5

NOULS = {
    "usable_fact": "Assume the researcher has read the source and `finding` reports it accurately (you cannot open links; do not doubt the source for that reason). `finding.claim` is one specific, checkable statement (a fact, number, date, rule or a named person's stated view, not a generality or a bundle of several claims), backed by `finding.quote` where one is given, that a letter to `reader.role` could state, credited to `finding.publisher`, without overstating it.",
    "rule_risk": "Using `finding.claim` in a letter to `reader.role` would break one of these rules: it mentions credit, credit scoring, loans, lending, borrowers or repayments; it implies a named institution is behind, failing or non-compliant; or it depends on a client story or field evidence that has not been cleared and anonymised.",
}

SCORES = {
    "relevance": ("How directly `finding` bears on what `reader.role` is dealing with right now (`reader.current_pressures`) and on the email `topic`.",
        ["Unrelated to this reader or the topic",
         "Relevant to the reader's sector or the topic in general",
         "Directly about one of the reader's current pressures or the exact topic of the email"]),
    "newness": ("How much `finding` would tell `reader.role` something they do not already know (`reader.already_knows`).",
        ["The reader already knows this",
         "Adds a useful detail, number or angle to something the reader knows",
         "Genuinely new to a well-informed person in the reader's role"]),
    "authority": ("How much weight `reader.role` would give the source of `finding` (`finding.publisher`, `finding.type`).",
        ["Unknown, anonymous or self-interested source (for example a vendor's own marketing)",
         "Credible but secondary: news coverage, a blog, a commentator",
         "Authoritative: the regulator, official data, a named research or advisory firm's own report (for example McKinsey, BCG, Bain, PwC, Deloitte, EY, KPMG), or a named senior leader speaking first-hand"]),
    "currency": ("How current `finding` is on `today`, judged from `finding.date`.",
        ["Older than two years, or undated",
         "Between three months and two years old",
         "From the last three months, or about a date that is still ahead"]),
}
WEIGHTS = {"relevance": 0.4, "newness": 0.2, "authority": 0.2, "currency": 0.2}


def build_questions():
    qs = {k: {"type": "noul", "instructions": v} for k, v in NOULS.items()}
    for k, (instr, crit) in SCORES.items():
        qs[k] = {"type": "score", "instructions": instr, "criteria": crit}
    return qs


def build_state(finding, reader, topic, today):
    f = {k: finding.get(k, "") for k in ("claim", "quote", "publisher", "title", "type", "date", "url")}
    return {"today": today, "topic": topic,
            "reader": {k: v for k, v in reader.items() if k != "sample_company"}, "finding": f}


def decide(r):
    if r["rule_risk"] >= HARD_P:
        return "DROP", f"rule risk {r['rule_risk']:.2f}"
    if r["usable_fact"] < HARD_P:
        why = f"not usable as a stated fact ({r['usable_fact']:.2f}): use as background only"
        return ("MAYBE", why) if r["relevance"] >= KEEP_RELEVANCE else ("DROP", why)
    if r["relevance"] >= KEEP_RELEVANCE and r["score"] >= KEEP_SCORE:
        return "KEEP", "relevant, usable"
    if r["score"] >= MAYBE_SCORE:
        return "MAYBE", f"relevance {r['relevance']:.2f}, score {r['score']:.2f}"
    return "DROP", f"relevance {r['relevance']:.2f}, score {r['score']:.2f}"


def as_fact(f):
    src = ", ".join(x for x in (f.get("publisher"), f.get("title"), f.get("date")) if x)
    return f"{f['claim'].rstrip('.')} ({src})."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("campaign")
    ap.add_argument("research")
    ap.add_argument("--env")
    ap.add_argument("--only", help="comma-separated finding ids")
    ap.add_argument("--readers", help="comma-separated reader ids (default: every reader in the campaign)")
    ap.add_argument("--apply", action="store_true", help="append KEEP findings to allowed_facts in campaign.json")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    camp_path, res_path = Path(a.campaign), Path(a.research)
    camp = json.loads(camp_path.read_text(encoding="utf-8"))
    res = json.loads(res_path.read_text(encoding="utf-8"))
    readers = a.readers.split(",") if a.readers else list(camp["readers"])
    today = datetime.date.today().isoformat()
    topic = res.get("topic", "")
    unread = [f for f in res["findings"] if f.get("read") == "none"]
    findings = [f for f in res["findings"] if f.get("read") != "none"]
    if a.only:
        findings = [f for f in findings if f["id"] in set(a.only.split(","))]

    if a.dry_run:
        print(json.dumps({"state": build_state(findings[0], camp["readers"][readers[0]], topic, today),
                          "questions": build_questions()}, indent=2, ensure_ascii=False))
        return

    key = load_key(a.env)
    questions = build_questions()
    rows, tokens = [], 0
    for f in findings:
        for rid in readers:
            resp = system_one(key, build_state(f, camp["readers"][rid], topic, today), questions)
            tokens += sum(v for v in resp.get("usage", {}).values() if isinstance(v, (int, float)))
            ans = resp["answers"]
            r = {"id": f["id"], "reader": rid, "publisher": f.get("publisher", ""), "date": f.get("date", "")}
            for k in NOULS:
                r[k] = ans[k]["noul"]
            for k in SCORES:
                r[k] = ans[k]["score"]
            r["score"] = round(sum(WEIGHTS[k] * r[k] / 2 for k in SCORES), 3)
            r["decision"], r["why"] = decide(r)
            r["claim"] = f["claim"]
            rows.append(r)
            print(f"{r['id']:6} {rid:16} {r['decision']:5} {r['score']:.2f}  {r['why']}")
    print(f"tokens used: {tokens}")

    rows.sort(key=lambda r: ({"KEEP": 0, "MAYBE": 1, "DROP": 2}[r["decision"]], -r["score"]))
    out_csv, out_md = res_path.with_name("context_scores.csv"), res_path.with_name("context_report.md")
    if rows:
        with open(out_csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    lines = [f"# Context relevance (Jev), {today}\n", f"Topic: {topic}\n",
             "| Finding | Reader | Decision | Score | Relevance | New | Authority | Current | Usable | Source | Claim |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['id']} | {r['reader']} | **{r['decision']}** | {r['score']:.2f} | {r['relevance']:.2f} | "
                     f"{r['newness']:.2f} | {r['authority']:.2f} | {r['currency']:.2f} | {r['usable_fact']:.2f} | "
                     f"{r['publisher']} {r['date']} | {r['claim']} |")
    if unread:
        lines += ["\n## To download (gated, not yet read)\n"]
        lines += [f"- [{f.get('title', f['id'])}]({f.get('url', '')}) · {f.get('publisher', '')} · {f.get('date', '')}"
                  f" · {f.get('why', '')}" for f in unread]
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out_csv} and {out_md}")

    if a.apply:
        keep_ids = {r["id"] for r in rows if r["decision"] == "KEEP"}
        added = 0
        for f in findings:
            fact = as_fact(f)
            if f["id"] in keep_ids and fact not in camp["allowed_facts"]:
                camp["allowed_facts"].append(fact)
                added += 1
        camp_path.write_text(json.dumps(camp, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"Added {added} finding(s) to allowed_facts in {camp_path}")


if __name__ == "__main__":
    main()

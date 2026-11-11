r"""Subject-line and pre-header lab: Jev sees each letter the way an executive's inbox shows it, and code picks the winner.

candidates.json maps email id -> list of candidates. A candidate is a subject string, or
{"subject": ..., "preheader": ...} to test a different pre-header too. The letter's current subject and
pre-header are always scored as the baseline.

  python subject_lab.py campaign.json candidates.json            # score, print winners, write subject_lab_results.json
  python subject_lab.py campaign.json candidates.json --apply    # score and write the winners into campaign.json
  python subject_lab.py campaign.json --apply-saved              # write winners from the last saved run (no API calls),
                                                                 # after reviewing or editing subject_lab_results.json

Winner rule: score = open + 0.5*credible + 0.125*glance - 0.5*salesy, among candidates the body pays off
(payoff >= 0.5). Scores within TIE of the best are a tie: the current subject stays if it is in the tie,
otherwise the least salesy candidate wins. If nothing is paid off, add a sentence that delivers the promise.
"""
import argparse
import json
import sys
from pathlib import Path

from judge import QUESTIONS_SPEC, fill, load_key, system_one

Q = {
    "open": {"type": "noul", "instructions": "Seeing only `inbox.sender`, `inbox.subject` and `inbox.preview` among dozens of emails, `reader.role` would open this one."},
    "glance": {"type": "score", "instructions": "From `inbox.subject` and `inbox.preview` alone, how quickly `reader.role` understands what this email offers and why it concerns them.",
               "criteria": QUESTIONS_SPEC["first_glance"][2]},
    "salesy": {"type": "noul", "instructions": "`inbox.subject` and `inbox.preview` look like vendor marketing, hype or clickbait."},
    "credible": {"type": "noul", "instructions": "`inbox.subject` reads as something a thoughtful senior peer would write to this executive: specific, credible and free of hype."},
    "payoff": {"type": "noul", "instructions": "The email body (`body`) fully delivers what `inbox.subject` promises or implies."},
}


TIE = 0.03


def score(r):
    return r["open"] + 0.5 * r["credible"] + 0.125 * r["glance"] - 0.5 * r["salesy"]


def pick(rows):
    """rows[0] is the current subject. Apply the payoff filter, then the tie rule."""
    pool = [r for r in rows if r["payoff"] >= 0.5] or rows
    top = max(r["score"] for r in pool)
    tied = [r for r in pool if r["score"] >= top - TIE]
    return rows[0] if rows[0] in tied else min(tied, key=lambda r: r["salesy"])


def apply_winners(camp, results):
    changed = 0
    E = {e["id"]: e for e in camp["emails"]}
    for i, v in results.items():
        w, cur = v["winner"], v["rows"][0]
        if (w["subject"], w["preheader"]) != (cur["subject"], cur["preheader"]):
            E[i].setdefault("subject_previous", E[i]["subject"])
            E[i]["subject"], E[i]["preheader"] = w["subject"], w["preheader"]
            changed += 1
    return changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("campaign")
    ap.add_argument("candidates", nargs="?")
    ap.add_argument("--env")
    ap.add_argument("--apply", action="store_true", help="write winning subject/pre-header back into campaign.json")
    ap.add_argument("--apply-saved", action="store_true", help="apply winners from the saved subject_lab_results.json")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    camp_path = Path(a.campaign)
    camp = json.loads(camp_path.read_text(encoding="utf-8"))
    saved = camp_path.with_name("subject_lab_results.json")
    if a.apply_saved:
        n = apply_winners(camp, json.loads(saved.read_text(encoding="utf-8")))
        camp_path.write_text(json.dumps(camp, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"Applied {n} saved winners to {camp_path}. Rerun judge.py on those letters.")
        return
    if not a.candidates:
        sys.exit("Pass a candidates file, or --apply-saved.")
    cands = json.loads(Path(a.candidates).read_text(encoding="utf-8"))
    E = {e["id"]: e for e in camp["emails"]}
    key = load_key(a.env)
    sender = camp.get("sender_display", "The team")
    results, changed = {}, 0

    for i, options in cands.items():
        e = E[i]
        reader = camp["readers"][e["readers"][0]]
        body = fill(e["body"], reader)
        tests = [{"subject": e["subject"], "preheader": e.get("preheader", "")}]
        for c in options:
            c = {"subject": c} if isinstance(c, str) else c
            tests.append({"subject": c["subject"], "preheader": c.get("preheader", e.get("preheader", ""))})
        rows = []
        for t in tests:
            st = {"reader": {k: v for k, v in reader.items() if k != "sample_company"},
                  "inbox": {"sender": sender, "subject": fill(t["subject"], reader), "preview": fill(t["preheader"], reader)},
                  "body": body}
            ans = system_one(key, st, Q)["answers"]
            r = {**t, "open": ans["open"]["noul"], "glance": ans["glance"]["score"], "salesy": ans["salesy"]["noul"],
                 "credible": ans["credible"]["noul"], "payoff": ans["payoff"]["noul"]}
            r["score"] = score(r)
            rows.append(r)
        cur = rows[0]
        eligible = [r for r in rows if r["payoff"] >= 0.5]
        best = pick(rows)
        results[i] = {"rows": rows, "winner": best, "current_won": best is cur, "paid_off": bool(eligible)}
        print(f"\n{i}")
        for r in rows:
            tag = " (current)" if r is cur else ""
            mark = "  <== WINNER" if r is best else ""
            print(f"  open {r['open']:.2f}  cred {r['credible']:.2f}  salesy {r['salesy']:.2f}  payoff {r['payoff']:.2f}  score {r['score']:.2f}  "
                  f"'{r['subject']}'{tag}{mark}")
        if not eligible:
            print("  ! the body pays off none of these subjects: add a sentence that delivers the promise, then rerun")

    out = saved
    out.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    n = len(results)
    avg = lambda k, pick: sum(pick(v)[k] for v in results.values()) / n
    for k in ("open", "credible", "salesy"):
        print(f"AVERAGE {k:8}: current {avg(k, lambda v: v['rows'][0]):.2f} -> winners {avg(k, lambda v: v['winner']):.2f}")
    if a.apply:
        changed = apply_winners(camp, results)
        camp_path.write_text(json.dumps(camp, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"Applied {changed} new subject lines to {camp_path}. Rerun judge.py on those letters.")
    print(f"Wrote {out}" + ("" if a.apply else ". To use the winners without re-scoring: --apply-saved"))


if __name__ == "__main__":
    main()

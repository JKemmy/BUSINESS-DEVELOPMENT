r"""Export a campaign as paste-ready GoHighLevel copy: a CSV (one row per letter) and a Markdown file.

Merge fields become GHL's {{contact.first_name}} and {{contact.company_name}}.

  python export_ghl.py campaign.json      # writes <name>-ghl.csv and <name>-ghl.md next to campaign.json
"""
import csv
import json
import sys
from pathlib import Path


def ghl(s):
    return s.replace("{first_name}", "{{contact.first_name}}").replace("{company}", "{{contact.company_name}}")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    camp_path = Path(sys.argv[1])
    camp = json.loads(camp_path.read_text(encoding="utf-8"))
    E = {e["id"]: e for e in camp["emails"]}
    order = [(t["name"], L) for t in camp.get("sequence", {}).get("tracks", []) for L in t["letters"]]
    if not order:
        order = [("", {"id": i, "day": ""}) for i in E]
    name = camp.get("name", "campaign")
    rows, md = [], [f"# {name}: GoHighLevel copy\n", f"From: {camp.get('sender_display', 'The team')}\n"]
    for track, L in order:
        e = E[L["id"]]
        row = {"track": track, "day": L.get("day", ""), "id": e["id"], "subject": ghl(e["subject"]),
               "preheader": ghl(e.get("preheader", "")), "body": ghl(e["body"]), "note": L.get("note", "")}
        rows.append(row)
        md += [f"## {track} · {row['day']} ({e['id']})", f"**Subject:** {row['subject']}  ", f"**Pre-header:** {row['preheader']}",
               "", "```", row["body"], "```", ""]
    with open(camp_path.with_name(f"{name}-ghl.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    camp_path.with_name(f"{name}-ghl.md").write_text("\n".join(md), encoding="utf-8")
    print(f"Wrote {name}-ghl.csv and {name}-ghl.md ({len(rows)} letters)")


if __name__ == "__main__":
    main()

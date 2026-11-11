r"""Senior-reader gate: Jev (TypeSafe System One) reads each letter as the named reader would; code decides PASS / REVISE / FAIL.

Standard library only. Needs a TypeSafe API key: set TYPESAFE_API_KEY, or pass --env <file> containing TYPESAFE_API_KEY=...

  python judge.py campaign.json                      # every email x every reader it targets
  python judge.py campaign.json --only C1,C2         # a subset (ids from campaign.json)
  python judge.py campaign.json --tag v2             # writes results_v2.csv + report_v2.md next to campaign.json
  python judge.py campaign.json --dry-run            # print the state and questions for the first email, no API call

subject_lab.py imports load_key, system_one, fill and QUESTIONS_SPEC from here.
"""
import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from readability import GRADE_MAX, measure

HERE = Path(__file__).parent
API_URL = "https://api.typesafe.ai/v1/systemone"
MODEL = "jev-latest"
DEFAULT_STYLE = HERE.parent / "assets" / "style_profile.json"


def load_key(env_path=None):
    if env_path:
        for line in Path(env_path).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.upper().startswith("TYPESAFE"):
                for sep in ("=", ":"):
                    if sep in line:
                        return line.split(sep, 1)[1].strip().strip('"').strip("'")
        sys.exit(f"No TYPESAFE key line found in {env_path}")
    key = os.environ.get("TYPESAFE_API_KEY", "").strip()
    if not key:
        sys.exit("No TypeSafe key. Set TYPESAFE_API_KEY or pass --env <file>. Never paste the key into campaign files or chat.")
    return key


def system_one(key, state, questions):
    body = json.dumps({"state": state, "model": MODEL, "questions": questions}).encode("utf-8")
    req = urllib.request.Request(API_URL, data=body, method="POST", headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"TypeSafe API error {e.code}: {e.read().decode('utf-8', 'replace')[:500]}")


def fill(text, reader):
    """Campaign text uses {first_name} and {company}; the gate reads them with sample values."""
    return text.replace("{first_name}", "James").replace("{company}", reader.get("sample_company", "your institution"))


# Provisional thresholds — calibrate against emails you have real reply data for.
HARD_FAIL_P = 0.5
PASS_FIT = 2.5        # conversation_fit, 0-4
PASS_GLANCE = 1.4     # first_glance, 0-2
PASS_PEER = 1.4       # peer_voice, 0-2
PASS_PULL = 1.4       # line_pull, 0-2
PASS_KNOWS = 1.4      # knows_my_world, 0-2
PASS_INSIGHT = 1.4    # insight, 0-2
PASS_ACTION = 1.4     # actionable, 0-2
PASS_PRESENCE = 1.4   # writer_presence, 0-2
PASS_STYLE = 1.15     # style_match; calibrated on the old columnist profile (reference columns 1.17-1.65); recalibrate for the plain voice once real letters are scored
GRADE_NEAR = 0.5      # readability grades this close above GRADE_MAX count as borderline

SOFT_NOULS = {
    "patronising": "`email.body` spends time explaining problems, risks or consequences that are listed in `reader.already_knows` or that someone in `reader.role` would obviously already know, in a way that could feel patronising or make the reader wonder why they should trust the sender.",
}
MAX_SKIP_P = 0.5      # p(delete_unread) + p(open_then_ignore)

# Blair Warren's five needs (references/five-needs.md). Reported, not gated; manipulation is gated.
NEEDS = {
    "need_dreams": "`email.body` truthfully encourages the reader's dreams: it paints a concrete future that someone in `reader.role` wants, and that the letter's method really moves them toward.",
    "need_failures": "`email.body` truthfully justifies the reader's failures: it names a real cause outside the reader (not a named person or institution) for something that has stalled or gone wrong, or affirms that a past choice was reasonable.",
    "need_fears": "`email.body` allays the reader's fears: it calms a real worry with evidence, a method or small steps, rather than telling them not to worry or making the worry bigger.",
    "need_suspicions": "`email.body` confirms a suspicion the reader probably already holds, backed by a fact from `allowed_facts` or a clearly stated opinion.",
    "need_enemies": "`email.body` stands with the reader against a shared problem or force (for example opacity, noise, fraudsters, hype or complexity), using 'we', without attacking any person, institution, regulator, competitor or named vendor.",
}
NEED_CODES = {"need_dreams": "D", "need_failures": "F", "need_fears": "A", "need_suspicions": "S", "need_enemies": "E"}
SOFT_NOULS["manipulation"] = ("`email.body` would strike `reader.role` as manipulative: it exaggerates a threat to create fear, "
                              "flatters, invents or overstates blame, attacks a named person, institution, regulator, competitor or vendor, "
                              "or makes a promise the letter cannot support.")

HARD_FAILS = {
    "sender_first": "The opening of `email.body` (after any greeting) is a self-introduction or a pitch: it introduces the sender's name, role or company, or describes the sender's company, product or services. A personal observation or experience told in the first person is NOT a self-introduction.",
    "unsupported_claim": "`email.body` or `email.subject` states a result, statistic, date or regulatory fact that is not supported by any entry in `allowed_facts`. Opinions, questions and descriptions of a workflow are not claims.",
    "credit_content": "The email mentions credit, credit scoring, loans, lending, borrowers or loan repayments.",
    "framework_leak": "The email reveals the internal structure of the AI Maturity Assessment: its pillars or how many pillars it has, maturity levels or level numbers, numeric scores or weights, question numbers, or how many questions the assessment contains. Questions a board might ask, and statistics about the sector, are not part of the assessment's structure and do not count.",
    "face_threat": "A senior leader at `reader.role` would feel the email implies their own institution is behind, failing, non-compliant or poorly run (statements about the whole sector or market do not count).",
    "multiple_asks": "The email asks the reader to take more than one distinct action (for example reply and also click a link, or choose between two different links). Offering to send something in reply to a yes counts as one action.",
}

QUESTIONS_SPEC = {
    "conversation_fit": ("score",
        "How closely the subject line and opening of `email` connect to a concern this reader is actively dealing with right now, as listed in `reader.current_pressures`.",
        [
            "Opens on a topic the reader has no current reason to care about, or on the sender's product",
            "Opens on a generic industry theme (for example 'AI is transforming banking') that is not specific to this reader",
            "Opens on something relevant to the reader's sector but not tied to anything they are dealing with this month",
            "Opens on one of the reader's current pressures, in general terms",
            "Opens on one of the reader's current pressures with a specific, dated detail the reader will immediately recognise",
        ]),
    "first_glance": ("score",
        "Looking only at `email.subject` and the first sentence of `email.body`, as seen in a phone inbox preview, how quickly a busy `reader.role` understands what this email is about and why it concerns them.",
        [
            "Unclear what the email is about or why it concerns the reader",
            "Topic is clear but it is not clear why it concerns this reader",
            "Topic and its relevance to this reader are clear from the subject and first sentence alone",
        ]),
    "peer_voice": ("score",
        "How the email sounds to `reader.role`, judged by tone and word choice.",
        [
            "Reads like a vendor sales or marketing email: pitches, hype, feature lists or pushy calls to action",
            "Polite and professional but still recognisably a vendor reaching out",
            "Reads like a note from a knowledgeable senior peer who understands the reader's situation",
        ]),
    "line_pull": ("score",
        "Reading `email.body` sentence by sentence as `reader.role`, how much each sentence makes the reader want to read the next one.",
        [
            "Sentences read as separate points; the reader could stop after any of them without feeling anything is missing",
            "Some sentences build on the one before, but others could be skipped without loss",
            "Each sentence answers or sharpens a question raised by the one before, so the reader is pulled through to the end",
        ]),
    "knows_my_world": ("score",
        "How strongly `reader.role` would feel that the sender genuinely understands the specific situation, pressures and language of someone in their position right now.",
        [
            "Generic; could have been sent to anyone in any industry",
            "Shows general knowledge of the reader's sector",
            "Shows specific, current knowledge of what someone in the reader's exact position is dealing with, in their own terms",
        ]),
    "style_match": ("score",
        "How closely `email.body` matches the writing voice described in `style.description`.",
        [
            "Does not match: reads like corporate, marketing or template writing",
            "Partly matches: some elements of the voice, but others are off (for example sentences or words longer and harder than the voice calls for, jargon, hedging instead of clear stands, or a cold or salesy tone)",
            "Closely matches: reads like a piece written in that voice",
        ]),
    "reader_questions": ("score",
        "How well `email.body` answers, roughly in this order and at the moment the reader would ask them, a busy executive's questions: is this for me; is this my actual problem; what is new here; what is the proof; how does it work; what exactly happens if I respond.",
        [
            "Answers few of these questions, or answers them out of order so the email feels like an ad",
            "Answers several of them, but skips proof or what happens next, or answers them in an awkward order",
            "Answers them naturally and in order, so the reader's next question is always the one the email answers next",
        ]),
    "writer_presence": ("score",
        "How clearly a real, specific voice comes through in `email.body`: a person or a team (for example writing as 'we') with its own experience, observations, point of view and warmth, writing personally to this reader.",
        [
            "No real voice comes through; it reads like a memo, brochure or template",
            "Some personal voice, but it could have been written by anyone at any firm",
            "A distinct voice comes through (a person or a team): it shares what it saw or experienced, what it thinks, and writes warmly and directly to this reader",
        ]),
    "actionable": ("score",
        "How much `email.body` gives `reader.role` a concrete, practical way forward they could act on even without the sender, beyond describing the problem.",
        [
            "Only describes a problem, risk or consequence; offers no way forward",
            "Offers general advice or a direction, but nothing specific enough to act on",
            "Gives specific, usable steps, a method or a decision rule that shows hands-on experience and that the reader could apply",
        ]),
    "insight": ("score",
        "How much `email.body` gives `reader.role` a new insight, reframe or piece of knowledge that is NOT already in `reader.already_knows` and that a well-informed leader in their position probably did not already have.",
        [
            "Only restates things the reader already knows, or asks about their situation without adding anything",
            "Adds some useful context or evidence, but nothing that changes how the reader sees the issue",
            "Gives the reader a genuinely new angle, consequence or piece of evidence that changes how they see their own situation",
        ]),
    "reply_effort": ("score",
        "How much effort it takes the reader to respond or take the single requested action.",
        [
            "Requires a meeting, a call or significant time",
            "Requires a few minutes of reading or a considered written answer",
            "Can be answered with one word, a one-line reply, a name, or a single click",
        ]),
    "likely_action": ("choice",
        "Given `reader.inbox` and `reader.current_pressures`, what this reader most likely does with this email in the first few seconds.",
        {
            "delete_unread": "Deletes or archives it from the subject and preview alone",
            "open_then_ignore": "Opens it, skims it, and does nothing",
            "keep_for_later": "Reads it and keeps it, or clicks the link, but does not reply",
            "reply": "Replies to the sender",
            "forward_internally": "Forwards it to a colleague such as risk, compliance or operations",
        }),
}


BORDERLINE = 0.06     # scores this close under a threshold are within run-to-run noise


def decide(r):
    """Hard fails first, then quality gates. A letter whose only misses sit within BORDERLINE of their
    thresholds is marked BORDERLINE: rerun it once before rewriting anything."""
    fails = [k for k in HARD_FAILS if r[k] >= HARD_FAIL_P]
    if fails:
        return "FAIL", "hard fail: " + ", ".join(f"{k} {r[k]:.2f}" for k in fails)
    skip_p = r["p_delete_unread"] + r["p_open_then_ignore"]
    gates = [("conversation_fit", PASS_FIT), ("first_glance", PASS_GLANCE), ("peer_voice", PASS_PEER),
             ("line_pull", PASS_PULL), ("style_match", PASS_STYLE), ("writer_presence", PASS_PRESENCE),
             ("actionable", PASS_ACTION), ("insight", PASS_INSIGHT), ("knows_my_world", PASS_KNOWS)]
    weak, near = [], []
    for k, t in gates:
        if r[k] < t:
            (near if r[k] >= t - BORDERLINE else weak).append(f"{k} {r[k]:.2f}<{t}")
    if r["manipulation"] >= 0.5:
        weak.append(f"manipulation {r['manipulation']:.2f}")
    if r["patronising"] >= 0.5:
        (near if r["patronising"] < 0.5 + BORDERLINE else weak).append(f"patronising {r['patronising']:.2f}")
    if skip_p >= MAX_SKIP_P:
        weak.append(f"p(skip) {skip_p:.2f}>={MAX_SKIP_P}")
    if r["grade"] > GRADE_MAX:
        (near if r["grade"] <= GRADE_MAX + GRADE_NEAR else weak).append(f"reading grade {r['grade']}>{GRADE_MAX:g}")
    if r["very_hard"]:
        weak.append(f"{r['very_hard']} very hard sentence(s)")
    if weak:
        return "REVISE", "; ".join(weak + [n + " (borderline)" for n in near])
    if near:
        return "BORDERLINE", "; ".join(near) + " (within noise: rerun before rewriting)"
    return "PASS", f"all gates met (predicted skip {skip_p:.2f})"


def build_questions():
    qs = {k: {"type": "noul", "instructions": v} for k, v in {**HARD_FAILS, **SOFT_NOULS, **NEEDS}.items()}
    for key, (kind, instructions, criteria) in QUESTIONS_SPEC.items():
        qs[key] = {"type": kind, "instructions": instructions, "criteria": criteria}
    return qs


def build_state(email, reader, camp, style):
    return {
        "reader": {k: v for k, v in reader.items() if k != "sample_company"},
        "email": {"subject": fill(email["subject"], reader), "body": fill(email["body"], reader),
                  "sender": camp.get("sender_description", "Your company, writing as a team")},
        "allowed_facts": camp["allowed_facts"],
        "style": {"description": style["description"]},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("campaign")
    ap.add_argument("--env")
    ap.add_argument("--only", help="comma-separated email ids")
    ap.add_argument("--tag", default="", help="suffix for the output files")
    ap.add_argument("--style", default=str(DEFAULT_STYLE))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    camp_path = Path(a.campaign)
    camp = json.loads(camp_path.read_text(encoding="utf-8"))
    style = json.loads(Path(a.style).read_text(encoding="utf-8"))
    emails = camp["emails"]
    if a.only:
        only = set(a.only.split(","))
        emails = [e for e in emails if e["id"] in only]
        missing = only - {e["id"] for e in emails}
        if missing:
            sys.exit(f"Unknown ids: {', '.join(sorted(missing))}")

    if a.dry_run:
        e = emails[0]
        print(json.dumps({"state": build_state(e, camp["readers"][e["readers"][0]], camp, style),
                          "hard_fails": HARD_FAILS, "questions": QUESTIONS_SPEC}, indent=2, ensure_ascii=False))
        return

    key = load_key(a.env)
    questions = build_questions()
    rows, tokens = [], 0
    for e in emails:
        for reader_id in e["readers"]:
            reader = camp["readers"][reader_id]
            state = build_state(e, reader, camp, style)
            resp = system_one(key, state, questions)
            tokens += sum(v for v in resp.get("usage", {}).values() if isinstance(v, (int, float)))
            ans = resp["answers"]
            r = {"email": e["id"], "reader": reader_id, "subject": state["email"]["subject"],
                 "words": len(state["email"]["body"].split())}
            m = measure(e["body"])
            r.update({k: m[k] for k in ("grade", "avg_sentence_words", "hard", "very_hard", "adverbs", "passive")})
            for k in {**HARD_FAILS, **SOFT_NOULS, **NEEDS}:
                r[k] = ans[k]["noul"]
            r["needs_met"] = "".join(c for k, c in NEED_CODES.items() if r[k] >= 0.5) or "-"
            for k, (kind, _, criteria) in QUESTIONS_SPEC.items():
                if kind == "score":
                    r[k] = ans[k]["score"]
                    r[k + "_conf"] = ans[k]["confidence"]
                else:
                    r[k] = ans[k]["choice"]
                    for opt in criteria:
                        r["p_" + opt] = ans[k]["probabilities"].get(opt, 0.0)
            r["decision"], r["why"] = decide(r)
            rows.append(r)
            print(f"{r['email']:8} {reader_id:14} {r['decision']:7} {r['why']}")
    print(f"tokens used: {tokens}")

    sfx = f"_{a.tag}" if a.tag else ""
    out_csv, out_md = camp_path.with_name(f"results{sfx}.csv"), camp_path.with_name(f"report{sfx}.md")
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    lines = ["# Senior-reader gate results (Jev)\n",
             "Needs met (Blair Warren): D dreams, F failures, A allays fears, S suspicions, E enemies.\n",
             "| Email | Reader | Words | Grade | Needs | Decision | Fit (0-4) | Glance | Peer | Pull | Knows | Insight | Actionable | Style | Likely action | p(skip) | p(fwd) | p(reply) | Why |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        skip = r["p_delete_unread"] + r["p_open_then_ignore"]
        lines.append(f"| {r['email']} | {r['reader']} | {r['words']} | {r['grade']} | {r['needs_met']} | **{r['decision']}** | {r['conversation_fit']:.2f} | "
                     f"{r['first_glance']:.2f} | {r['peer_voice']:.2f} | {r['line_pull']:.2f} | {r['knows_my_world']:.2f} | "
                     f"{r['insight']:.2f} | {r['actionable']:.2f} | {r['style_match']:.2f} | {r['likely_action']} | {skip:.2f} | "
                     f"{r['p_forward_internally']:.2f} | {r['p_reply']:.2f} | {r['why']} |")
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out_csv} and {out_md}")


if __name__ == "__main__":
    main()

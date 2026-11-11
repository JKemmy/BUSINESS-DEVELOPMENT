r"""Hemingway-style readability check for a letter. Standard library only; no API call.

  python readability.py campaign.json            # every letter in the campaign
  python readability.py campaign.json --only H-F2

Reports the reading grade (Flesch-Kincaid), average sentence length, hard and very hard sentences,
adverbs and passive voice, the same things the Hemingway Editor highlights. judge.py imports measure()
and gates on it: the target is a grade a 10-year-old can read (grade 5, no higher than 6).
The greeting and everything from the sign-off down are not counted.
"""
import argparse
import json
import re
import sys
from pathlib import Path

GRADE_MAX = 6.0          # a 10-year-old reads at about grade 5; 6 is the ceiling
HARD_GRADE = 10          # Hemingway marks these sentences yellow
VERY_HARD_GRADE = 14     # and these red
MIN_WORDS_TO_GRADE = 8   # short sentences are never hard

SIGN_OFFS = ("warm regards", "kind regards", "best regards", "regards", "best,", "thanks,", "thank you,")
NOT_ADVERBS = {"only", "early", "daily", "weekly", "monthly", "quarterly", "yearly", "family", "reply", "apply",
               "supply", "rely", "july", "italy", "likely", "friendly", "costly", "timely", "lonely", "holy",
               "ugly", "silly", "belly", "fly", "ally", "rally", "tally", "bully", "jelly", "assembly", "anomaly"}
IRREGULAR_PP = {"known", "shown", "given", "taken", "made", "done", "seen", "written", "built", "sent", "held",
                "kept", "paid", "bought", "told", "found", "left", "run", "set", "put", "cut", "read", "led",
                "spent", "brought", "caught", "taught", "thought", "won", "met", "understood", "drawn", "chosen"}
BE = r"(?:am|is|are|was|were|be|been|being|get|gets|got|gotten)"


def syllables(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|[^laeiouy]ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def letter_text(body):
    """Drop the greeting line and everything from the sign-off down."""
    lines = body.replace("\r", "").split("\n")
    if lines and re.match(r"^\s*(dear|hi|hello)\b", lines[0], re.I):
        lines = lines[1:]
    out = []
    for ln in lines:
        if ln.strip().lower().startswith(SIGN_OFFS):
            break
        out.append(ln)
    return "\n".join(out)


def sentences(text):
    parts = []
    for block in re.split(r"\n\s*\n|\n(?=\s*(?:\d+[.)]|[-*•])\s)", text):
        block = re.sub(r"^\s*(?:\d+[.)]|[-*•])\s+", "", block.strip()).replace("\n", " ")
        parts += [s.strip() for s in re.split(r"(?<=[.!?])[\"')\]]*\s+(?=[\"'(\[]?[A-Z0-9])", block) if s.strip()]
    return parts


def words_of(s):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’%.-]*", s)


def fk_grade(n_words, n_sents, n_syll):
    if not n_words or not n_sents:
        return 0.0
    return 0.39 * n_words / n_sents + 11.8 * n_syll / n_words - 15.59


def measure(body):
    sents = sentences(letter_text(body))
    all_words, hard, very_hard = [], [], []
    for s in sents:
        ws = words_of(s)
        all_words += ws
        if len(ws) >= MIN_WORDS_TO_GRADE:
            g = fk_grade(len(ws), 1, sum(map(syllables, ws)))
            if g >= VERY_HARD_GRADE:
                very_hard.append(s)
            elif g >= HARD_GRADE:
                hard.append(s)
    text = " ".join(sents)
    adverbs = [w for w in re.findall(r"\b[A-Za-z]+ly\b", text) if w.lower() not in NOT_ADVERBS]
    passive = re.findall(rf"\b{BE}\s+(?:\w+ly\s+)?(\w+ed|{'|'.join(IRREGULAR_PP)})\b", text, re.I)
    n_syll = sum(map(syllables, all_words))
    return {
        "grade": round(fk_grade(len(all_words), len(sents), n_syll), 1),
        "sentences": len(sents),
        "avg_sentence_words": round(len(all_words) / len(sents), 1) if sents else 0.0,
        "longest_sentence_words": max((len(words_of(s)) for s in sents), default=0),
        "hard": len(hard), "very_hard": len(very_hard),
        "adverbs": len(adverbs), "passive": len(passive),
        "hard_sentences": hard, "very_hard_sentences": very_hard, "adverb_list": adverbs,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("campaign")
    ap.add_argument("--only", help="comma-separated email ids")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    emails = json.loads(Path(a.campaign).read_text(encoding="utf-8"))["emails"]
    if a.only:
        emails = [e for e in emails if e["id"] in set(a.only.split(","))]
    for e in emails:
        m = measure(e["body"])
        ok = "OK " if m["grade"] <= GRADE_MAX and not m["very_hard"] else "FIX"
        print(f"{ok} {e['id']:10} grade {m['grade']:>4}  avg {m['avg_sentence_words']:>4} words/sentence  "
              f"hard {m['hard']}  very hard {m['very_hard']}  adverbs {m['adverbs']}  passive {m['passive']}")
        for s in m["very_hard_sentences"]:
            print(f"      very hard: {s}")
        for s in m["hard_sentences"]:
            print(f"      hard:      {s}")


if __name__ == "__main__":
    main()

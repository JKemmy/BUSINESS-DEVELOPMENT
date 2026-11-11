r"""Compare two judge.py result files (before / after an edit), overall and letter by letter.

  python compare.py results_v1.csv results_v2.csv
"""
import csv
import sys

HARD = ["sender_first", "unsupported_claim", "credit_content", "framework_leak", "face_threat", "multiple_asks"]
COLS = ["line_pull", "insight", "actionable", "peer_voice", "writer_presence", "style_match"]


def load(p):
    return {(r["email"], r["reader"]): r for r in csv.DictReader(open(p, encoding="utf-8"))}


def skip(r):
    return float(r["p_delete_unread"]) + float(r["p_open_then_ignore"])


def summary(rows):
    n = len(rows)
    hard = sum(any(float(r[k]) >= 0.5 for k in HARD) for r in rows)
    passed = sum(r["decision"] == "PASS" for r in rows)
    border = sum(r["decision"] == "BORDERLINE" for r in rows)
    return (f"{n} letters | hard fails {hard} | PASS {passed} | BORDERLINE {border} | skip {sum(map(skip, rows)) / n:.2f} | "
            f"forward {sum(float(r['p_forward_internally']) for r in rows) / n:.2f} | "
            f"reply {sum(float(r['p_reply']) for r in rows) / n:.2f}")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a, b = load(sys.argv[1]), load(sys.argv[2])
    common = [k for k in a if k in b]
    if not common:
        sys.exit("No letter/reader pairs in common. compare.py matches rows by email id and reader; "
                 "give a rewrite the same id as the letter it replaces, or compare the two report files by eye.")
    print("BEFORE ", summary([a[k] for k in common]))
    print("AFTER  ", summary([b[k] for k in common]))
    print(f"\n{'letter':10} {'skip':>11} {'forward':>11} " + " ".join(f"{c:>15}" for c in COLS))
    for k in common:
        x, y = a[k], b[k]
        cells = [f"{skip(x):.2f}>{skip(y):.2f}", f"{float(x['p_forward_internally']):.2f}>{float(y['p_forward_internally']):.2f}"]
        cells += [f"{float(x[c]):.2f}>{float(y[c]):.2f}" for c in COLS]
        print(f"{k[0]:10} " + " ".join(f"{c:>11}" for c in cells[:2]) + " " + " ".join(f"{c:>15}" for c in cells[2:]))


if __name__ == "__main__":
    main()

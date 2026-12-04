"""Flag wrapped lines in a rendered resume PDF that fill less than 1/3 of the text width.

Usage: python check_short_lines.py resume.pdf [--ratio 0.333]
A "wrapped line" is a line that continues the paragraph above it (not a bullet start,
not a heading, not a role/date line). Exit code 1 if any short lines are found.
"""
import re, sys, pdfplumber

def lines_of(page):
    words = page.extract_words(keep_blank_chars=False, use_text_flow=True)
    rows = {}
    for w in words:
        key = round(w["top"] / 3)
        rows.setdefault(key, []).append(w)
    out = []
    for k in sorted(rows):
        ws = sorted(rows[k], key=lambda w: w["x0"])
        out.append({"x0": ws[0]["x0"], "x1": ws[-1]["x1"], "text": " ".join(w["text"] for w in ws),
                    "size": ws[0].get("bottom", 0) - ws[0].get("top", 0)})
    return out

def main():
    path = sys.argv[1]
    ratio = float(sys.argv[sys.argv.index("--ratio") + 1]) if "--ratio" in sys.argv else 1 / 3
    bad = []
    with pdfplumber.open(path) as pdf:
        for pno, page in enumerate(pdf.pages, 1):
            ls = lines_of(page)
            if not ls:
                continue
            left = min(l["x0"] for l in ls)
            right = max(l["x1"] for l in ls)
            width = right - left
            for i in range(1, len(ls)):
                cur, prev = ls[i], ls[i - 1]
                if cur["text"].startswith("•") or cur["text"].isupper():
                    continue
                # continuation: starts at/after the previous line's text indent and previous line was nearly full
                if re.search(r"((19|20)\d\d|Present)\s*$", prev["text"]):
                    continue  # line right after a role/date line is a sub-heading, not a wrap
                prev_full = (prev["x1"] - left) > 0.85 * width
                if not prev_full:
                    continue
                if (cur["x1"] - cur["x0"]) < ratio * width:
                    bad.append((pno, cur["text"]))
    for pno, t in bad:
        print(f"page {pno}: short line -> {t!r}")
    print("OK: no short lines" if not bad else f"{len(bad)} short line(s) found")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()

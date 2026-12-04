"""Fail if a one-page resume PDF leaves too much blank space at the bottom.

Usage: python check_page_fill.py resume.pdf [--max-gap 0.3] [--margin 0.5]
Gap is measured from the last text line to the bottom margin, in inches.
Also checks that the SUMMARY renders as exactly 3 lines.
"""
import sys, pdfplumber

def main():
    path = sys.argv[1]
    max_gap = float(sys.argv[sys.argv.index("--max-gap") + 1]) if "--max-gap" in sys.argv else 0.3
    margin = float(sys.argv[sys.argv.index("--margin") + 1]) if "--margin" in sys.argv else 0.5
    with pdfplumber.open(path) as pdf:
        if len(pdf.pages) != 1:
            print(f"FAIL: {len(pdf.pages)} pages (must be exactly 1)"); sys.exit(1)
        pg = pdf.pages[0]
        words = pg.extract_words()
        if not words:
            print("FAIL: no text found"); sys.exit(1)
        last = max(w["bottom"] for w in words)
        rows = sorted({round(w["top"]) for w in words})
        def row_text(y):
            return " ".join(w["text"] for w in words if round(w["top"]) == y).strip()
        tops = [y for y in rows if row_text(y) in ("SUMMARY", "EXPERIENCE")]
        summary_lines = None
        if len(tops) == 2:
            summary_lines = len([y for y in rows if tops[0] < y < tops[1]])
        gap = (pg.height - margin * 72 - last) / 72
    ok = gap <= max_gap
    print(f"gap below last line: {gap:.2f} in (limit {max_gap} in)")
    print("OK: page is full" if ok else "FAIL: add content or spacing")
    if summary_lines is not None:
        good = summary_lines == 3
        ok = ok and good
        print(f"summary: {summary_lines} rendered lines " + ("OK" if good else "FAIL (must be exactly 3)"))
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()

"""Score a tailored resume the way a keyword-based ATS would read it.

Usage:
    python ats_score.py <resume.pdf|.docx|.md|.txt> <jd_keywords.json> [--min 85]

jd_keywords.json (written in Step 1, updated in Step 2):
{
  "target_title": "Data Infrastructure Engineer",
  "keywords": [
    {"term": "Apache Spark", "tier": "must", "aliases": ["Spark", "PySpark"], "supported": true},
    {"term": "real-time",    "tier": "nice", "aliases": ["real time"],         "supported": true},
    {"term": "Rust",         "tier": "must", "aliases": [],                    "supported": false}
  ]
}
  tier:      "must" | "nice" | "soft"   (soft = soft skills / domain terms)
  supported: false when the master resume has no evidence for it (it is a gap,
             it must NOT be added, and it is excluded from the score target).

Score out of 100:
  40  must-have keywords present (supported ones only)
  15  nice-to-have keywords present (supported ones only)
   5  soft skill / domain terms present (supported ones only)
  15  must-have keywords evidenced in EXPERIENCE bullets, not only Skills/Summary
  10  target job title appears (summary or a role line)
  15  parseability (text layer, standard headings + order, contact info, dates, one page)
 minus a small stuffing penalty (any term repeated more than 8 times; >5 is a warning)

Exit code 1 if the score is below --min (default 85) or a supported must-have is missing.
"""
import json, re, sys
from pathlib import Path

HEADINGS = ["SUMMARY", "EXPERIENCE", "SKILLS", "EDUCATION"]


def read_text(path):
    p = Path(path)
    pages = 1
    if p.suffix.lower() == ".pdf":
        import pdfplumber
        with pdfplumber.open(p) as pdf:
            pages = len(pdf.pages)
            text = "\n".join((pg.extract_text() or "") for pg in pdf.pages)
    elif p.suffix.lower() == ".docx":
        import docx
        d = docx.Document(p)
        text = "\n".join(par.text for par in d.paragraphs)
        for t in d.tables:
            for row in t.rows:
                text += "\n" + " ".join(c.text for c in row.cells)
    else:
        text = p.read_text(encoding="utf-8")
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)  # markdown links -> anchor text
        text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    return text, pages


def norm(s):
    s = s.lower()
    s = s.replace("\u2019", "'")
    s = re.sub(r"[\u2010-\u2015\-/_]", " ", s)          # hyphens, dashes, slashes -> space
    s = re.sub(r"[^a-z0-9+#.\s]", " ", s)                # keep c++, c#, .net
    s = re.sub(r"(?<![a-z0-9])\.|\.(?![a-z0-9])", " ", s)  # drop sentence periods
    return re.sub(r"\s+", " ", s).strip()


def pattern(term):
    toks = norm(term).split()
    if not toks:
        return None
    last = re.escape(toks[-1]) + r"(?:s|es)?"
    body = r"\s".join([re.escape(t) for t in toks[:-1]] + [last])
    return re.compile(r"(?<![a-z0-9+#])" + body + r"(?![a-z0-9+#])")


def count(term_obj, text_n):
    forms = [term_obj["term"]] + term_obj.get("aliases", [])
    spans = sorted(m.span() for f in forms if (pt := pattern(f)) for m in pt.finditer(text_n))
    n, end = 0, -1
    for a, b in spans:  # overlapping alias matches ("REST APIs" / "APIs") count once
        if a >= end:
            n, end = n + 1, b
        else:
            end = max(end, b)
    return n


def sections(text):
    lines = text.splitlines()
    idx = {}
    for i, ln in enumerate(lines):
        key = ln.strip().upper().rstrip(":")
        for h in HEADINGS + ["WORK EXPERIENCE", "PROFESSIONAL EXPERIENCE", "PROFESSIONAL SUMMARY", "TECHNICAL SKILLS"]:
            if key == h or key == "## " + h or key.lstrip("# ").strip() == h:
                canon = next(c for c in HEADINGS if c in h)
                idx.setdefault(canon, i)
    order = sorted(idx.items(), key=lambda kv: kv[1])
    out = {}
    for n, (name, start) in enumerate(order):
        end = order[n + 1][1] if n + 1 < len(order) else len(lines)
        out[name] = "\n".join(lines[start + 1:end])
    return out, [name for name, _ in order]


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    resume, kwfile = sys.argv[1], sys.argv[2]
    minimum = float(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 85
    spec = json.loads(Path(kwfile).read_text())
    text, pages = read_text(resume)
    tn = norm(text)
    secs, found_order = sections(text)
    exp_n = norm(secs.get("EXPERIENCE", ""))

    report, score = [], 0.0
    kws = spec.get("keywords", [])

    def tier_score(tier, weight):
        items = [k for k in kws if k.get("tier") == tier and k.get("supported", True)]
        if not items:
            return weight, [], []
        hit = [k for k in items if count(k, tn) > 0]
        miss = [k["term"] for k in items if count(k, tn) == 0]
        return weight * len(hit) / len(items), hit, miss

    s_must, hit_must, miss_must = tier_score("must", 40)
    s_nice, _, miss_nice = tier_score("nice", 15)
    s_soft, _, miss_soft = tier_score("soft", 5)
    score += s_must + s_nice + s_soft

    must_supported = [k for k in kws if k.get("tier") == "must" and k.get("supported", True)]
    in_exp = [k for k in must_supported if count(k, exp_n) > 0]
    only_elsewhere = [k["term"] for k in hit_must if count(k, exp_n) == 0]
    s_ctx = 15 * len(in_exp) / len(must_supported) if must_supported else 15
    score += s_ctx

    title = spec.get("target_title", "")
    s_title = 0
    if title:
        tpat = pattern(title)
        if tpat and tpat.search(tn):
            s_title = 10
        else:
            words = [w for w in norm(title).split() if len(w) > 2]
            if words and all(pattern(w).search(tn) for w in words):
                s_title = 5
    else:
        s_title = 10
    score += s_title

    parse, parse_notes = 0, []
    if len(tn.split()) > 200 and "(cid:" not in text:
        parse += 4
    else:
        parse_notes.append("text layer thin or garbled (cid: glyphs); ATS may read nothing")
    present = [h for h in HEADINGS if h in found_order]
    parse += 4 * len([h for h in ["SUMMARY", "EXPERIENCE", "EDUCATION"] if h in present]) / 3
    if [h for h in found_order if h in HEADINGS] == [h for h in HEADINGS if h in found_order]:
        parse += 2
    else:
        parse_notes.append(f"section order {found_order} differs from {HEADINGS}")
    missing_h = [h for h in ["SUMMARY", "EXPERIENCE", "SKILLS", "EDUCATION"] if h not in present]
    if missing_h:
        parse_notes.append(f"standard heading(s) not detected: {missing_h}")
    email = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text)
    phone = re.search(r"\(?\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{4}", text)
    parse += 2 * bool(email) + 1 * bool(phone)
    if not email: parse_notes.append("no email found in body text (keep contact info out of page headers)")
    if not phone: parse_notes.append("no phone found in body text")
    if re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.? \d{4}\b", text, re.I):
        parse += 1
    else:
        parse_notes.append("no 'Mon YYYY' dates detected")
    if pages == 1:
        parse += 1
    else:
        parse_notes.append(f"{pages} pages")
    score += parse

    stuffed = []
    for k in kws:
        c = count(k, tn)
        if c > 5:
            stuffed.append(f"{k['term']} x{c}")
    penalty = min(6, 2 * len([x for x in stuffed if int(x.rsplit('x',1)[1]) > 8]))
    score -= penalty

    unsupported_present = [k["term"] for k in kws if not k.get("supported", True) and count(k, tn) > 0]
    all_terms = [k for k in kws if k.get("tier") in ("must", "nice")]
    raw_match = 100 * sum(1 for k in all_terms if count(k, tn) > 0) / len(all_terms) if all_terms else 100

    print(f"ATS SCORE: {score:.0f}/100  (target >= {minimum:.0f})")
    print(f"  must-have coverage     {s_must:5.1f}/40   missing: {miss_must or 'none'}")
    print(f"  nice-to-have coverage  {s_nice:5.1f}/15   missing: {miss_nice or 'none'}")
    print(f"  soft/domain terms      {s_soft:5.1f}/5    missing: {miss_soft or 'none'}")
    print(f"  must-haves in bullets  {s_ctx:5.1f}/15   only in Skills/Summary: {only_elsewhere or 'none'}")
    print(f"  title match            {s_title:5.1f}/10   target: {title!r}")
    print(f"  parseability           {parse:5.1f}/15   {'; '.join(parse_notes) or 'clean'}")
    if stuffed:
        print(f"  repetition {'penalty  -' + str(penalty) if penalty else 'warning   '}     {stuffed} (reads as stuffing to a human; vary wording)")
    print(f"Raw JD keyword match (incl. gaps): {raw_match:.0f}%")
    gaps = [k["term"] for k in kws if not k.get("supported", True)]
    if gaps:
        print(f"Unsupported (gaps, intentionally absent): {gaps}")
    if unsupported_present:
        print(f"CHECK HONESTY: gap keywords appear in resume: {unsupported_present}")
    fail = score < minimum or bool(miss_must)
    print("RESULT: PASS" if not fail else "RESULT: FIX AND RE-RENDER")
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()

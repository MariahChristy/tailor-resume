"""Flag early-career signals in a tailored resume.

Usage: python check_seniority.py <resume.pdf|.docx|.md>
Hard fails (exit 1): weak/junior verbs, objective-style summary, student-era
content (coursework, GPA, student government, clubs, varsity, internships),
beginner skill hedges, too few bullets showing scope beyond the candidate.
Warnings: filler tools in Skills.
"""
import re, sys
from pathlib import Path

WEAK = [r"\bassisted\b", r"\bhelped\b", r"\bparticipated in\b", r"\bworked on\b",
        r"\bresponsible for\b", r"\bcontributed to\b", r"\bsupported\b", r"\blearned\b",
        r"\bexposure to\b", r"\binvolved in\b", r"\btasked with\b", r"\bgot to\b"]
OBJECTIVE = [r"\bseeking\b", r"\blooking for (an|a) (opportunity|role|position)\b",
             r"\beager to\b", r"\bopportunity to (learn|grow)\b", r"\baspiring\b",
             r"\bpassionate\b", r"\bhard.?working\b", r"\bquick learner\b", r"\bmotivated\b"]
STUDENT = [r"\bcoursework\b", r"\bgpa\b", r"\bstudent government\b", r"\bvarsity\b",
           r"\bclub\b", r"\bintern(ship)?\b", r"\bteaching assistant\b", r"\bhonors?\b",
           r"\bscholarship\b", r"\bcapstone\b", r"\bdean'?s list\b"]
HEDGE = [r"\bfamiliar with\b", r"\bbasic knowledge\b", r"\bbeginner\b", r"\bexposure\b"]
FILLER_SKILLS = [r"\bms office\b", r"\bmicrosoft (word|excel|office)\b", r"\bgit\b",
                 r"\bjira\b", r"\bhtml5?\b", r"\bcss\b", r"\bagile\b", r"\bslack\b"]
# Scope beyond self: other teams, standards, ownership, leadership, adoption, money.
SCOPE = [r"\bteams?\b", r"\badopt", r"\bstandards?\b", r"\bowned\b", r"\bown\b", r"\bled\b",
         r"\blead\b", r"\bmentor", r"\barchitect", r"\bdesigned\b", r"\bend to end\b",
         r"\bacross\b", r"\borg", r"\bplatform\b", r"\bself serve\b", r"\$\d",
         r"\bcost\b", r"\bspend\b", r"\bdecisions?\b", r"\bfrom scratch\b", r"\b0 to 1\b",
         r"\bcompany\b", r"\bproduction\b"]


def text_of(path):
    p = Path(path)
    if p.suffix.lower() == ".pdf":
        import pdfplumber
        with pdfplumber.open(p) as pdf:
            return "\n".join((pg.extract_text() or "") for pg in pdf.pages)
    if p.suffix.lower() == ".docx":
        import docx
        return "\n".join(par.text for par in docx.Document(p).paragraphs)
    return p.read_text(encoding="utf-8")


def section(text, name, nxt):
    m = re.search(rf"^{name}\s*$(.*?)(^({'|'.join(nxt)})\s*$|\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def bullets(text):
    out, cur = [], None
    for ln in section(text, "EXPERIENCE", ["SKILLS", "EDUCATION"]).splitlines():
        s = ln.strip()
        if s.startswith(("•", "●", "-", "*")):
            if cur: out.append(cur)
            cur = s.lstrip("•●-* ").strip()
        elif cur and s and not re.search(r"\b(19|20)\d\d\b", s) and not s.isupper():
            cur += " " + s
        else:
            if cur: out.append(cur)
            cur = None
    if cur: out.append(cur)
    return out


def hits(patterns, s):
    return [m.group(0) for p in patterns for m in re.finditer(p, s, re.I)]


def main():
    t = text_of(sys.argv[1])
    fails, warns = [], []
    summary = section(t, "SUMMARY", ["EXPERIENCE"])
    skills = section(t, "SKILLS", ["EDUCATION"])
    edu = section(t, "EDUCATION", ["ZZZ"])
    bl = bullets(t)

    for b in bl:
        if h := hits(WEAK, b):
            fails.append(f"junior verb {h} in: {b[:70]}...")
    if h := hits(OBJECTIVE, summary):
        fails.append(f"objective-style summary wording: {h}")
    body = section(t, "EXPERIENCE", ["SKILLS", "EDUCATION"]) + edu
    if h := hits(STUDENT, body):
        fails.append(f"student-era content on the page: {sorted(set(x.lower() for x in h))}")
    if h := hits(HEDGE, t):
        fails.append(f"skill hedges: {h}")
    if h := hits(FILLER_SKILLS, skills):
        warns.append(f"baseline tools in Skills (cut to free space): {sorted(set(h))}")

    if bl:
        scoped = [b for b in bl if hits(SCOPE, b)]
        ratio = len(scoped) / len(bl)
        line = f"bullets showing scope beyond self: {len(scoped)}/{len(bl)} ({ratio:.0%}, need >= 60%)"
        if ratio < 0.6:
            fails.append(line)
        elif ratio < 0.75:
            warns.append(line)
        print(line)

    for f in fails: print("FAIL:", f)
    for w in warns: print("WARN:", w)
    print("OK: reads mid-career" if not fails else f"{len(fails)} early-career signal(s) to fix")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()

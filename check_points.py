"""Check bullet rules in a tailored resume .docx.

Usage: python check_points.py resume.docx
Flags: a role whose bullet count is off its budget (current role, i.e. the first
role listed, 4 to 5; volunteer 1; any other role at most 3), a bullet longer than two sentences,
any colon, hyphen, en dash or em dash inside a bullet, and a Summary
paragraph that is not center-aligned. Exit 1 on any hit.
"""
import re, sys, docx

def is_bullet(p):
    if p.style is not None and "List" in p.style.name:
        return True
    return p._p.pPr is not None and p._p.pPr.numPr is not None or p.text.strip().startswith(("•", "\u2022"))

def budget(role, first_role):
    if "volunteer" in role.lower():
        return (1, 1)
    if role == first_role:
        return (4, 5)
    return (1, 3)


def main():
    d = docx.Document(sys.argv[1])
    hits, role, counts = [], "(top)", {}
    paras = [q for q in d.paragraphs if q.text.strip()]
    for i, q in enumerate(paras):
        if q.text.strip().upper() == "SUMMARY" and i + 1 < len(paras):
            jc = paras[i + 1]._p.pPr.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}jc') if paras[i + 1]._p.pPr is not None else None
            val = jc.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val') if jc is not None else "left"
            if val != "center":
                hits.append(f"[SUMMARY] text is {val}-aligned (must be centered)")
            break
    for p in d.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        if is_bullet(p):
            counts[role] = counts.get(role, 0) + 1
            body = t.lstrip("•\u2022 ").strip()
            sentences = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", body) if s]
            if len(sentences) > 2:
                hits.append(f"[{role}] >2 sentences: {body[:70]}...")
            if re.search(r"[:\-\u2010-\u2015]", body):
                hits.append(f"[{role}] colon/hyphen/dash: {body[:70]}...")
        elif t.isupper():
            role = t
        elif any(r.bold for r in p.runs if r.text.strip()) and ("|" in t or "\t" in p.text):
            role = t.split("\t")[0][:60]  # a role line; italic project sub-headings don't reset it
    roles = [r for r in counts if not r.isupper() and r != "(top)"]
    first_role = roles[0] if roles else None
    for r, n in counts.items():
        lo, hi = budget(r, first_role)
        if not lo <= n <= hi:
            want = f"{lo}" if lo == hi else f"{lo} to {hi}"
            hits.append(f"[{r}] {n} bullets (budget {want})")
    for h in hits:
        print(h)
    print("OK: point rules pass" if not hits else f"{len(hits)} issue(s)")
    sys.exit(1 if hits else 0)

if __name__ == "__main__":
    main()

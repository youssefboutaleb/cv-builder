#!/usr/bin/env python3
"""Build one CV version and check it against CV-BUILDER.md.

python3 build.py data-engineer [--final [--docx]]
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

import typst, yaml

HERE = Path(__file__).resolve().parent
BANNED = ("passionate results-driven dynamic motivated exceptional outstanding expert guru ninja "
          "detail-oriented leverage utilise spearheaded synergy").split() + ["team player", "proven track record"]
DUTY = ["responsible for", "worked on", "helped with", "involved in", "tasks included"]
PRONOUNS = r"\b(I|my|me|we|our)\b"
KEY_SECTIONS = {"en": ("Technical Skills", "Professional Experience", "Languages"),
                "fr": ("Compétences techniques", "Expérience professionnelle", "Langues"),
                "pt": ("Competências técnicas", "Experiência profissional", "Idiomas")}


def load(version):
    path = HERE / "versions" / f"{version}.yaml"
    if not path.exists():
        names = ", ".join(sorted(p.stem for p in path.parent.glob("*.yaml")))
        sys.exit(f"No version '{version}'. Available: {names}")
    v = yaml.safe_load(path.read_text("utf-8"))
    m = yaml.safe_load((HERE / v.get("master", "master.yaml")).read_text("utf-8"))
    spec = (HERE / "CV-BUILDER.md").read_text("utf-8")
    t = yaml.safe_load(re.search(r"```yaml\n(.*?)```", spec, re.S).group(1))
    return v, m, t


def roles(v, m):
    """Selected roles in master order, each with its chosen bullets."""
    unknown = set(v["experience"]) - {r["id"] for r in m["experience"]}
    if unknown:
        sys.exit(f"Roles not in the master file: {', '.join(sorted(unknown))}")
    return [(r, [next(b for b in r["bullets"] if b["id"] == i) for i in v["experience"][r["id"]]])
            for r in m["experience"] if r["id"] in v["experience"]]


def open_items(v, m):
    """Missing and unconfirmed facts used by this version."""
    p = m["person"]
    texts = [v["headline"], v["summary"], p["phone"], *p["links"], *m["languages"]]
    entries = [r for r, _ in roles(v, m)] + [b for _, bs in roles(v, m) for b in bs]
    entries += [e for e in m["education"] if e["id"] in v["education"]]
    for e in (e for e in m["projects"] if e["id"] in v["projects"]):
        entries += [e, *e["bullets"]]
    for e in entries:
        texts += [e.get("title", ""), e.get("meta", ""), e.get("text", "")]
    texts += [m["certifications"][c] for c in v["certifications"]]
    texts += [i for g in v["skills"] for i in m["skills"][g]["items"]]
    missing = [x for s in texts for x in re.findall(r"\[MISSING: ([^\]]*)\]", s)]
    return list(dict.fromkeys(missing)), [e["confirm"] for e in entries if "confirm" in e]


def content_problems(v, m):
    out = []
    for i, (role, bs) in enumerate(roles(v, m)):
        name = role["title"]
        if len(bs) > 5:
            out.append(f"{name}: {len(bs)} bullets, maximum 5")
        if sum(b["text"].count("**") // 2 for b in bs) > 2:
            out.append(f"{name}: more than two bold phrases")
        ready = [b for b in bs if "[MISSING" not in b["text"]]
        if i < 2 and ready and sum(bool(re.search(r"\d", b["text"])) for b in ready) * 2 < len(ready):
            out.append(f"{name}: fewer than half the bullets have a number")
        for b in bs:
            text = b["text"]
            if text.count("**") > 2:
                out.append(f"{b['id']}: more than one bold phrase")
            if not text.rstrip("]").rstrip("*").endswith(".") and "[MISSING" not in text:
                out.append(f"{b['id']}: no full stop at the end")
            low = text.lower()
            out += [f"{b['id']}: remove '{w}'" for w in DUTY if w in low]
    prose = " ".join([v["headline"], v["summary"]] + [b["text"] for _, bs in roles(v, m) for b in bs])
    prose = re.sub(r"\[MISSING:[^\]]*\]", "", prose)
    out += [f"Banned word: {w}" for w in BANNED if re.search(rf"\b{re.escape(w)}\b", prose, re.I)]
    if v["language"] == "en":
        out += [f"Pronoun: {x}" for x in sorted(set(re.findall(PRONOUNS, prose)))]
    if not 4 <= len(v["skills"]) <= 6:
        out.append(f"{len(v['skills'])} skill groups, should be 4 to 6")
    if len(v["certifications"]) > 6:
        out.append("More than 6 certifications")
    return out


def layout_problems(v, t, pdf, inputs):
    def query(label):
        return [x["value"] for x in json.loads(typst.query(str(HERE / "cv.typ"), label, sys_inputs=inputs))]

    end = query("<end>")[0]
    pages, out, warn = end["page"], [], []
    if pages > t["page"]["max_pages"]:
        out.append(f"{pages} pages, maximum {t['page']['max_pages']}: cut content")
    if pages == 2 and end["y"] < 421:
        warn.append("Page 2 is less than half full: add evidence or cut to one page")
    if query("<first-role>")[0] > 1:
        out.append("The current role does not fit on page 1")
    out += [f"{b}: longer than two lines" for b in query("<long>")]
    if pdf.stat().st_size > 2.5e6:
        out.append("PDF is over 2.5 MB")
    if shutil.which("pdftotext"):
        text = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True).stdout
        lines = [x.strip() for x in text.replace("\f", "\n").splitlines()]
        spots = [lines.index(s) if s in lines else -1 for s in KEY_SECTIONS[v["language"]]]
        if -1 in spots or spots != sorted(spots) or t["bullet_list"]["glyph"] not in text:
            out.append("Text does not extract in the right order")
    else:
        warn.append("Text order not checked: install poppler-utils")
    return pages, out, warn


def write_docx(v, m, t, path, labels):
    from docx import Document
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    d = Document()
    d.core_properties.author, d.core_properties.title = m["person"]["name"], v["headline"]
    s, mg = d.sections[0], t["page"]["margin_cm"]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = (Cm(mg[k]) for k in ("left", "right", "top", "bottom"))
    base = {"name": "Title", "section_heading": "Heading 1", "job_title": "Heading 2", "bullet": "List Bullet"}
    for name in base.values():      # drop Word's own decoration
        el = d.styles[name].element
        for tag in ("w:pBdr", "w:contextualSpacing", "w:spacing", "w:kern"):
            for x in list(el.iter(qn(tag))):
                x.getparent().remove(x)
    for lvl in d.part.numbering_part.element.iter(qn("w:lvl")):
        txt = lvl.find(qn("w:lvlText"))
        if txt is not None and txt.get(qn("w:val")) == "\uf0b7":
            txt.set(qn("w:val"), t["bullet_list"]["glyph"])
            for f in lvl.iter(qn("w:rFonts")):
                for a in ("ascii", "hAnsi", "cs"):
                    f.set(qn("w:" + a), t["font"]["family"])
    lang = d.styles["Normal"].element.get_or_add_rPr()
    el = OxmlElement("w:lang")
    el.set(qn("w:val"), {"en": "en-GB", "fr": "fr-FR", "pt": "pt-PT"}[v["language"]])
    lang.append(el)

    def run(p, text, st, bold):
        r = p.add_run(text)
        r.font.size, r.bold, r.italic = Pt(st["size"]), bold, False
        r.font.color.rgb = RGBColor.from_string(t["color"][st["color"]][1:])
        fonts = r._r.get_or_add_rPr().get_or_add_rFonts()
        for a in ("ascii", "hAnsi", "cs"):
            fonts.set(qn("w:" + a), t["font"]["family"])
        return r

    def para(style, text, first=False, keep=False, links=None):
        st = t["styles"][style]
        p = d.add_paragraph(style=base.get(style, "Normal"))
        f = p.paragraph_format
        f.space_before, f.space_after = Pt(0 if first else st["before"]), Pt(st["after"])
        f.line_spacing, f.keep_with_next, f.widow_control = st["line"], keep, True
        if style == "bullet":
            f.left_indent, f.first_line_indent = Cm(t["bullet_list"]["hanging_cm"]), Cm(-t["bullet_list"]["hanging_cm"])
        for part in re.split("(" + "|".join(map(re.escape, links)) + ")", text) if links else [text]:
            for i, x in enumerate(part.split("**")):
                if not x:
                    continue
                r = run(p, x, st, st["weight"] == "bold" or i % 2 == 1)
                if links and part in links:
                    h = OxmlElement("w:hyperlink")
                    h.set(qn("r:id"), d.part.relate_to(links[part], RT.HYPERLINK, is_external=True))
                    r._r.addprevious(h)
                    h.append(r._r)

    def entry(e, bs, first):
        para("job_title", e["title"], first=first, keep=True)
        para("job_meta", e["meta"], keep=bool(bs))
        for i, b in enumerate(bs):
            para("bullet", b["text"], keep=i == 0 and len(bs) > 1)

    p = m["person"]
    para("name", p["name"])
    para("headline", v["headline"])
    para("contact", " | ".join(x for x in (p["location"], p.get("relocation")) if x))
    para("contact", f"{p['phone']} | {p['email']}", links={p["email"]: "mailto:" + p["email"]})
    para("contact", " | ".join(p["links"]), links={u: "https://" + u for u in p["links"] if u[0] != "["})
    para("section_heading", labels["summary"], keep=True)
    para("body", v["summary"])
    para("section_heading", labels["skills"], keep=True)
    for g in v["skills"]:
        para("body", f"**{m['skills'][g]['label']}:** " + ", ".join(m["skills"][g]["items"]))
    para("section_heading", labels["experience"], keep=True)
    for i, (r, bs) in enumerate(roles(v, m)):
        entry(r, bs, i == 0)
    for key in ("education", "projects"):
        picked = [next(e for e in m[key] if e["id"] == i) for i in v[key]]
        if picked:
            para("section_heading", labels[key], keep=True)
        for i, e in enumerate(picked):
            entry(e, e.get("bullets", []), i == 0)
    if v["certifications"]:
        para("section_heading", labels["certifications"], keep=True)
        for c in v["certifications"]:
            para("body", m["certifications"][c])
    para("section_heading", labels["languages"], keep=True)
    para("body", " | ".join(m["languages"]))
    d.save(path)


def main():
    a = argparse.ArgumentParser(description="Build one CV version.")
    a.add_argument("version")
    a.add_argument("--final", action="store_true", help="refuse to build while anything is open")
    a.add_argument("--docx", action="store_true", help="also write a DOCX (needs --final)")
    args = a.parse_args()
    if args.docx and not args.final:
        a.error("--docx needs --final, because a DOCX cannot show open items in red")
    a = args

    v, m, t = load(a.version)
    missing, confirm = open_items(v, m)
    problems = content_problems(v, m)
    for title, items in (("Missing", missing), ("To confirm", confirm)):
        if items:
            print(f"\n{title} ({len(items)})")
            print("\n".join(f"  - {x}" for x in items))
    if a.final and (missing or confirm):
        sys.exit("\nNot built: answer the items above first.")

    out = HERE / "output" / a.version      # one folder each, so applications never overwrite each other
    out.mkdir(parents=True, exist_ok=True)
    name = f"{'-'.join(m['person']['name'].split())}-{v['file_title']}-CV{'' if a.final else '-DRAFT'}"
    pdf = out / f"{name}.pdf"
    inputs = {"version": a.version, "final": str(a.final).lower()}
    typst.compile(str(HERE / "cv.typ"), output=str(pdf), sys_inputs=inputs)
    pages, layout, warnings = layout_problems(v, t, pdf, inputs)
    problems += layout
    if problems:
        print(f"\nTo fix ({len(problems)})")
        print("\n".join(f"  - {x}" for x in problems))
    if warnings:
        print("\nWarnings (these do not block a final build)")
        print("\n".join(f"  - {x}" for x in warnings))
    if a.final and problems:
        pdf.unlink()
        sys.exit("\nNot built: fix the items above first.")
    print(f"\nBuilt {pdf.relative_to(HERE)} ({pages} page{'s' * (pages > 1)})")

    if a.docx:
        src = (HERE / "cv.typ").read_text("utf-8")
        row = re.search(rf"^  {v['language']}: \((.*)\),$", src, re.M).group(1)
        write_docx(v, m, t, pdf.with_suffix(".docx"), dict(re.findall(r'(\w+): "([^"]*)"', row)))
        print(f"Built {pdf.with_suffix('.docx').relative_to(HERE)}")


if __name__ == "__main__":
    main()

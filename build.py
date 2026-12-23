#!/usr/bin/env python3
"""Build one CV version and check it against CV-BUILDER.md.

python3 build.py data-engineer [--final [--docx]]
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

import typst, yaml

HERE = Path(__file__).resolve().parent
FONTS = [str(HERE / "fonts")]
BANNED = ("passionate results-driven dynamic motivated exceptional outstanding expert guru ninja "
          "detail-oriented leverage utilise spearheaded synergy").split() + ["team player", "proven track record"]
DUTY = ["responsible for", "worked on", "helped with", "involved in", "tasks included"]
PRONOUNS = r"\b(I|my|me|we|our)\b"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
DATE = rf"(?:{'|'.join(MONTHS)}) \d{{4}}"
PROFILE_KEYS = {"skills", "experience", "projects", "certifications"}
NUMBER = r"(?<!\w)\d+(?:[.,]\d+)*"      # not the 8 of n8n
KEY_SECTIONS = ("Technical Skills", "Professional Experience", "Languages")


class Strict(yaml.SafeLoader):
    """YAML that refuses the same key twice, instead of silently keeping the last one."""


def _mapping(loader, node):
    keys = [k.value for k, _ in node.value]
    if twice := [k for k in dict.fromkeys(keys) if keys.count(k) > 1]:
        sys.exit(f"Not built: '{twice[0]}' is written twice in {Path(loader.name).name}, line {node.start_mark.line + 1}")
    return yaml.SafeLoader.construct_mapping(loader, node, deep=True)


Strict.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)


def read(path):
    with open(path, encoding="utf-8") as f:
        return yaml.load(f, Strict)


def load(version):
    path = HERE / "versions" / f"{version}.yaml"
    if not path.exists():
        names = ", ".join(sorted(p.stem for p in path.parent.glob("*.yaml")))
        sys.exit(f"No version '{version}'. Available: {names}")
    v = read(path)
    v["name"] = version
    base, profile = read(HERE / "master" / "base.yaml"), read(HERE / "master" / f"{v['profile']}.yaml")
    for file, problems in ((f"master/{v['profile']}.yaml", profile_problems(base, profile, v["profile"])),
                           (f"versions/{version}.yaml", tool_problems(base, v["profile"], {"headline": v["headline"], "summary": v["summary"]}))):
        if problems:
            sys.exit(f"Not built: fix {file} first.\n" + "\n".join(f"  - {x}" for x in problems))
    spec = (HERE / "CV-BUILDER.md").read_text("utf-8")
    t = yaml.safe_load(re.search(r"```yaml\n(.*?)```", spec, re.S).group(1))
    return v, merge(base, profile), t


def fact_of(entry, bullet):
    """The base fact behind a profile bullet. 'pipelines/short' is a second wording of 'pipelines'."""
    return entry["facts"].get(bullet.split("/")[0])


def short(tool):
    return re.sub(r"^(Microsoft|Apache) ", "", tool)


def tool_problems(base, name, texts):
    """Tools that the base allows only in other profiles. texts: where it is written -> what is written."""
    return [f"{where}: '{tool}' is not allowed in {name}" for tool, use in base["tools"].items()
            if isinstance(use, dict) and name not in use["only"]
            for where, text in texts.items() if has(short(tool), text)]


def profile_problems(base, profile, name):
    """A profile adds wording. It never adds or changes a fact."""
    texts = {f"skills, {g}": f"{s['label']}: {', '.join(s['items'])}" for g, s in profile["skills"].items()}
    texts |= {f"certification {c}": base["certifications"].get(c, "") for c in profile["certifications"]}
    out = [f"'{k}' belongs in base.yaml, a profile cannot change it" for k in profile if k not in PROFILE_KEYS]
    for key in ("experience", "projects"):
        entries = {e["id"]: e for e in base[key]}
        for i, bullets in (profile[key] or {}).items():
            if i not in entries:
                out.append(f"{key}: '{i}' is not in base.yaml")
                continue
            for b, text in bullets.items():
                f = fact_of(entries[i], b)
                if not f:
                    out.append(f"{i}: fact '{b}' is not in base.yaml")
                    continue
                where = f"{i}, {b}" if text else f"{i}, {b} (say, in base.yaml)"
                text = text or f.get("say")
                if not text:
                    out.append(f"{i}, {b}: write a sentence here, or a 'say' in base.yaml")
                    continue
                texts[where] = text
                known = re.findall(NUMBER, f["fact"])
                out += [f"{where}: tool '{t}' is not in the fact in base.yaml" for t in base["tools"]
                        if has(short(t), text) and not has(short(t), f["fact"])]
                out += [f"{where}: number '{n}' is not in the fact in base.yaml"
                        for n in dict.fromkeys(re.findall(NUMBER, plain(text))) if n not in known]
    out += [f"Certification '{c}' is not in base.yaml" for c in profile["certifications"] if c not in base["certifications"]]
    out += [f"Skill '{i}' is not under tools in base.yaml"
            for i in dict.fromkeys(i for g in profile["skills"].values() for i in g["items"]) if i not in base["tools"]]
    return out + tool_problems(base, name, texts)


def merge(base, profile):
    """Everything one profile may print: dates and titles from the base, sentences from the profile."""
    def entries(key):
        out = []
        for e in base[key]:
            bullets = []
            for b, text in ((profile[key] or {}).get(e["id"]) or {}).items():
                f = fact_of(e, b)
                bullets.append({"id": b, "text": text or f["say"], **({"confirm": f["confirm"]} if "confirm" in f else {})})
            out.append({**{k: x for k, x in e.items() if k != "facts"}, "bullets": bullets})
        return out

    return {"person": base["person"], "languages": base["languages"], "education": base["education"],
            "experience": entries("experience"), "projects": entries("projects"), "skills": profile["skills"],
            "certifications": {c: base["certifications"][c] for c in profile["certifications"]}}


def id_problems(v, m):
    """Ids used twice in the base, or chosen by the version but not in its profile."""
    out = []

    def compare(what, have, chosen):
        out.extend(f"{what} '{i}' is in base.yaml twice" for i in dict.fromkeys(have) if have.count(i) > 1)
        out.extend(f"{what} '{i}' is not in this profile" for i in chosen if i not in have)

    compare("Role", [r["id"] for r in m["experience"]], v["experience"])
    for r in m["experience"]:
        compare(f"{r['id']}: bullet", [b["id"] for b in r["bullets"]], v["experience"].get(r["id"], []))
    compare("Education", [e["id"] for e in m["education"]], v["education"])
    compare("Project", [e["id"] for e in m["projects"]], v["projects"])
    compare("Skill group", list(m["skills"]), v["skills"])
    compare("Certification", list(m["certifications"]), v["certifications"])
    return out


def roles(v, m):
    """Selected roles in master order, each with its chosen bullets."""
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
        if i < 2 and ready and sum(bool(re.search(NUMBER, b["text"])) for b in ready) * 2 < len(ready):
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
    out += [f"Pronoun: {x}" for x in sorted(set(re.findall(PRONOUNS, prose)))]
    if not 4 <= len(v["skills"]) <= 6:
        out.append(f"{len(v['skills'])} skill groups, should be 4 to 6")
    if len(v["certifications"]) > 6:
        out.append("More than 6 certifications")
    return out


def plain(text):
    """Text without bold marks and open items."""
    return re.sub(r"\[MISSING:[^\]]*\]", "", text).replace("**", "")


def has(word, text):
    return re.search(rf"(?<!\w){re.escape(word)}(?!\w)", text, re.I) is not None


def keyword_problems(v, m):
    """Each proven keyword of the job post must be shown in a bullet, and should be in the skills."""
    skills = ", ".join(i for g in v["skills"] for i in m["skills"][g]["items"])
    bullets = " ".join(plain(b["text"]) for _, bs in roles(v, m) for b in bs)
    out, warn = [], []
    for k in v.get("keywords", []):
        if not has(k, bullets):
            out.append(f"Keyword '{k}': no bullet proves it. Pick a bullet that does, or remove the keyword")
        elif not has(k, skills):
            warn.append(f"Keyword '{k}': in a bullet but not in Technical Skills")
    if not v.get("keywords") and (HERE / "jobs" / f"{v['name']}.md").exists():
        warn.append("No keywords listed for this job post")
    return out, warn


def proof_problems(v, m):
    """Numbers of the summary must come from the profile. Skills should be shown in a bullet or certificate."""
    out, intro = [], plain(f"{v['headline']} {v['summary']}")
    years = re.search(r"(\d+)\+? years of experience", intro)
    if years and years[1] != str(m["person"].get("years")):
        out.append(f"Summary says {years[1]} years of experience, 'years' in base.yaml says {m['person'].get('years', 'nothing')}")
        intro = intro.replace(years[0], "")
    entries = [*m["experience"], *m["projects"]]
    facts = " ".join([str(m["person"].get("years", "")), *m["certifications"].values()]
                     + [plain(b["text"]) for e in entries for b in e["bullets"]])
    known = set(re.findall(NUMBER, facts))
    out += [f"Summary number '{n}' is not in any bullet of the profile"
            for n in dict.fromkeys(re.findall(NUMBER, intro)) if n not in known]
    shown = [b["text"] for _, bs in roles(v, m) for b in bs] + [m["certifications"][c] for c in v["certifications"]]
    shown = plain(" ".join(shown + [b["text"] for e in m["projects"] if e["id"] in v["projects"] for b in e["bullets"]]))
    skills = dict.fromkeys(i for g in v["skills"] for i in m["skills"][g]["items"] if "[MISSING" not in i)
    bare = [i for i in skills if not has(short(i), shown)]
    return out, [f"Skills with no bullet or certificate: {', '.join(bare)}. Be ready to prove them, or remove them"] if bare else []


def spelling_problems(v, m):
    """Unknown words in the text this version uses. words.txt holds the accepted names and tools."""
    try:
        import phunspell
    except ImportError:
        return [], ["Spelling not checked: run pip install -r requirements.txt"]
    known = {w.strip() for w in (HERE / "words.txt").read_text("utf-8").splitlines() if w.strip()}
    texts = [v["headline"], v["summary"], *m["languages"], *(m["certifications"][c] for c in v["certifications"])]
    for g in v["skills"]:
        texts += [m["skills"][g]["label"], *m["skills"][g]["items"]]
    for r, bs in roles(v, m):
        texts += [r["title"], r["meta"], *(b["text"] for b in bs)]
    for key in ("education", "projects"):
        for e in (e for e in m[key] if e["id"] in v[key]):
            texts += [e["title"], e.get("meta", ""), *(b["text"] for b in e.get("bullets", []))]
    words = dict.fromkeys(re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*", plain(" ".join(texts)).replace("’", "'")))
    lookup = phunspell.Phunspell("en_GB").lookup
    bad = [w for w in words if len(w) > 1 and w not in known and not lookup(w)
           and not all(p in known or lookup(p) for p in w.split("'") if len(p) > 1)]
    return [f"Spelling: '{w}' (fix it, or add it to words.txt if it is right)" for w in bad], []


def format_problems(v, m, t):
    """Simple format and design rules that a program can verify."""
    out, p = [], m["person"]
    if "[MISSING" not in p["phone"] and not re.fullmatch(r"\+\d[\d ]{7,18}", p["phone"]):
        out.append("Phone: use the country code and digits, like +216 00 000 000")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.\w+", p["email"]):
        out.append("Email address is not valid")
    out += [f"Link '{u}': write it without https:// or www" for u in p["links"] if re.match(r"https?:|www\.", u)]
    for g in v["skills"]:
        s = m["skills"][g]
        if not 3 <= len(s["items"]) <= 6:
            out.append(f"Skills, {s['label']}: {len(s['items'])} items, should be 3 to 6")
    ends = []
    for r, _ in roles(v, m):
        dates = r["meta"].rsplit(" | ", 1)[-1]
        if "[MISSING" in dates:
            continue
        if not re.fullmatch(rf"{DATE} – (?:{DATE}|Present)", dates):
            out.append(f"{r['title']}: write dates as 'Mar 2024 – Present', not '{dates}'")
        else:
            month, year = (dates.split(" – ")[1].split() + ["9999"])[:2]
            ends.append((int(year), MONTHS.index(month) if month in MONTHS else 0))
    if ends != sorted(ends, reverse=True):
        out.append("Roles are not in order, newest first")
    seen = [plain(b["text"]).strip().lower() for _, bs in roles(v, m) for b in bs if plain(b["text"]).strip(" .")]
    if len(seen) != len(set(seen)):
        out.append("The same bullet appears twice")
    for name in ("text", "muted", "accent"):
        ch = [int(t["color"][name][i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = (c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in ch)
        ratio = 1.05 / (0.2126 * r + 0.7152 * g + 0.0722 * b + 0.05)
        if ratio < 7:
            out.append(f"Colour '{name}' is too light to read easily ({ratio:.1f}:1, minimum 7:1)")
    return out


def layout_problems(v, t, pdf, inputs):
    def query(label):
        return [x["value"] for x in json.loads(typst.query(str(HERE / "cv.typ"), label, sys_inputs=inputs, font_paths=FONTS))]

    end = query("<end>")[0]
    pages, out, warn = end["page"], [], []
    if shutil.which("pdffonts"):
        used = subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True).stdout.splitlines()[2:]
        out += [f"Wrong font in the PDF: {f.split()[0]}" for f in used if t["font"]["family"] not in f.split()[0]]
    if pages > t["page"]["max_pages"]:
        out.append(f"{pages} pages, maximum {t['page']['max_pages']}: cut content")
    if pages == 2 and end["y"] < 421:
        warn.append("Page 2 is less than half full: add evidence or cut to one page")
    if query("<first-role>")[0] > 1:
        out.append("The current role does not fit on page 1")
    out += [f"{b}: longer than two lines" for b in query("<long>")]
    if query("<long-summary>"):
        out.append("Summary is longer than three lines")
    if pdf.stat().st_size > 2.5e6:
        out.append("PDF is over 2.5 MB")
    if shutil.which("pdftotext"):
        text = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True).stdout
        lines = [x.strip() for x in text.replace("\f", "\n").splitlines()]
        spots = [lines.index(s) if s in lines else -1 for s in KEY_SECTIONS]
        if -1 in spots or spots != sorted(spots) or t["bullet_list"]["glyph"] not in text:
            out.append("Text does not extract in the right order")
    else:
        warn.append("Text order not checked: install poppler-utils")
    return pages, out, warn


def write_docx(v, m, t, path, labels):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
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
                    f.set(qn("w:" + a), t["font"]["docx_family"])
    lang = d.styles["Normal"].element.get_or_add_rPr()
    el = OxmlElement("w:lang")
    el.set(qn("w:val"), "en-GB")
    lang.append(el)

    def run(p, text, st, bold):
        r = p.add_run(text)
        r.font.size, r.bold, r.italic = Pt(st["size"]), bold, False
        r.font.color.rgb = RGBColor.from_string(t["color"][st["color"]][1:])
        fonts = r._r.get_or_add_rPr().get_or_add_rFonts()
        for a in ("ascii", "hAnsi", "cs"):
            fonts.set(qn("w:" + a), t["font"]["docx_family"])
        return r

    def para(style, text, first=False, keep=False, links=None):
        st = t["styles"][style]
        p = d.add_paragraph(style=base.get(style, "Normal"))
        f = p.paragraph_format
        f.space_before, f.space_after = Pt(0 if first else st["before"]), Pt(st["after"])
        f.line_spacing, f.keep_with_next, f.widow_control = st["line"], keep, True
        if style in ("name", "headline", "contact") and t["header_alignment"] == "center":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if style == "section_heading":
            r, bdr, el = t["section_rule"], OxmlElement("w:pBdr"), OxmlElement("w:bottom")
            for k, x in (("val", "single"), ("sz", round(r["weight"] * 8)), ("space", r["gap"]), ("color", t["color"][r["color"]][1:])):
                el.set(qn("w:" + k), str(x))
            bdr.append(el)
            p._p.get_or_add_pPr().insert_element_before(
                bdr, "w:shd", "w:tabs", "w:suppressAutoHyphens", "w:spacing", "w:ind", "w:jc", "w:rPr")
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
    if ids := id_problems(v, m):
        sys.exit("Not built: fix these ids first.\n" + "\n".join(f"  - {x}" for x in ids))
    missing, confirm = open_items(v, m)
    keywords, warnings = keyword_problems(v, m)
    proof, unproven = proof_problems(v, m)
    spelling, more = spelling_problems(v, m)
    problems = content_problems(v, m) + format_problems(v, m, t) + keywords + proof + spelling
    warnings += unproven + more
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
    inputs = {"data": json.dumps({"version": v, "master": m}), "final": str(a.final).lower()}
    typst.compile(str(HERE / "cv.typ"), output=str(pdf), sys_inputs=inputs, font_paths=FONTS)
    pages, layout, more = layout_problems(v, t, pdf, inputs)
    problems += layout
    warnings += more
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
        row = re.search(r"^#let L = \((.*)\)$", src, re.M).group(1)
        write_docx(v, m, t, pdf.with_suffix(".docx"), dict(re.findall(r'(\w+): "([^"]*)"', row)))
        print(f"Built {pdf.with_suffix('.docx').relative_to(HERE)}")


if __name__ == "__main__":
    main()

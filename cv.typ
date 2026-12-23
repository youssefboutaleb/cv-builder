// CV template. Sizes, colours and spacing come from CV-BUILDER.md, section 3.
#let version = sys.inputs.at("version", default: "data-engineer")
#let final = sys.inputs.at("final", default: "false") == "true"

#let T = yaml(bytes(read("CV-BUILDER.md").match(regex("(?s)```yaml\n(.*?)```")).captures.at(0)))
#let V = yaml("versions/" + version + ".yaml")
#let M = yaml(V.at("master", default: "master.yaml"))

#let L = (summary: "Professional Summary", skills: "Technical Skills", experience: "Professional Experience", education: "Education", projects: "Selected Projects", certifications: "Certifications", languages: "Languages")

// ---------- helpers ----------
#let find(list, id) = {
  let hit = list.find(x => x.id == id)
  assert(hit != none, message: "'" + id + "' is not in master.yaml")
  hit
}

// **bold** and, in drafts, red [MISSING: ...]
#let rich(s) = {
  for (i, part) in s.split("**").enumerate() {
    let body = {
      let pos = 0
      for m in part.matches(regex("\[MISSING:[^\]]*\]")) {
        assert(not final, message: "Still missing: " + m.text)
        part.slice(pos, m.start)
        text(fill: red, m.text)
        pos = m.end
      }
      part.slice(pos)
    }
    if calc.odd(i) { strong(body) } else { body }
  }
}

// text plus, in drafts, its open question
#let fact(item, field) = {
  rich(item.at(field))
  if "confirm" in item {
    assert(not final, message: "Not confirmed: " + item.confirm)
    text(fill: red)[ \[CONFIRM: #item.confirm\]]
  }
}

// A line is 1.15 em: 0.905 above the baseline, 0.212 below, rest is gap. Same for any font.
#let styled(name, body) = {
  let s = T.styles.at(name)
  set text(size: s.size * 1pt, weight: s.weight, fill: rgb(T.color.at(s.color)))
  set par(leading: (s.line * 1.15 - 1.117) * s.size * 1pt)
  show heading: set text(size: s.size * 1pt)
  body
}
#let leading(name) = (T.styles.at(name).line * 1.15 - 1.117) * T.styles.at(name).size * 1pt
#let gap(prev, cur, first: false) = {
  let before = if first { 0 } else { T.styles.at(cur).before }
  (T.styles.at(prev).after + before) * 1pt + leading(cur)
}
#let line(name, prev, body, sticky: false, first: false) = block(
  above: gap(prev, name, first: first), below: 0pt, sticky: sticky, width: 100%, styled(name, body),
)

#let bullets(items, prev) = block(above: gap(prev, "bullet"), below: 0pt, styled("bullet", list(
  marker: T.bullet_list.glyph,
  indent: 0pt,
  body-indent: T.bullet_list.hanging_cm * 1cm - 3.7pt,
  spacing: gap("bullet", "bullet"),
  ..items.map(b => fact(b, "text")),
)))

#let section(title, prev) = {
  let r = T.section_rule
  block(
    above: gap(prev, "section_heading"), below: 0pt, sticky: true, width: 100%, inset: (bottom: r.gap * 1pt),
    stroke: (bottom: r.weight * 1pt + rgb(T.color.at(r.color))), styled("section_heading", heading(level: 1, title)),
  )
}

#let entry(e, prev, first: false, picked: ()) = {
  let head = {
    line("job_title", prev, heading(level: 2, rich(e.title)), sticky: true, first: first)
    line("job_meta", "job_title", fact(e, "meta"), sticky: picked.len() > 0)
  }
  // title, meta line and first two bullets never split across pages
  block(breakable: false, above: gap(prev, "job_title", first: first), below: 0pt, {
    head
    if picked.len() > 0 { bullets(picked.slice(0, calc.min(2, picked.len())), "job_meta") }
  })
  if picked.len() > 2 { bullets(picked.slice(2), "bullet") }
  // length check, read by build.py
  for b in picked {
    context {
      let w = (21 - T.page.margin_cm.left - T.page.margin_cm.right - T.bullet_list.hanging_cm) * 1cm
      let size(x) = measure(block(width: w, styled("bullet", x))).height
      if size(rich(b.text)) > size([A \ A \ A]) - 1pt [#metadata(b.id) <long>]
    }
  }
}

// ---------- page ----------
#set document(title: M.person.name + " - " + V.headline, author: M.person.name)
#set page(paper: "a4", margin: (
  top: T.page.margin_cm.top * 1cm, right: T.page.margin_cm.right * 1cm,
  bottom: T.page.margin_cm.bottom * 1cm, left: T.page.margin_cm.left * 1cm,
), fill: rgb(T.page.background))
#set text(
  font: (T.font.family, T.font.fallback), lang: "en", region: "GB",
  hyphenate: false, ligatures: false, top-edge: 0.905em, bottom-edge: -0.212em,
)
#set par(justify: false)
#show heading: it => it.body
#show heading: set text(weight: "bold")

// ---------- header ----------
#let p = M.person
#let weblink(u) = if u.starts-with("[") { rich(u) } else { link("https://" + u, u) }
#let head(name, prev, body) = line(name, prev, align(if T.header_alignment == "center" { center } else { left }, body))
#head("name", "contact", p.name)
#head("headline", "name", rich(V.headline))
#head("contact", "headline", rich((p.location, p.at("relocation", default: none)).filter(x => x != none).join(" | ")))
#head("contact", "contact", [#rich(p.phone) | #link("mailto:" + p.email, p.email)])
#head("contact", "contact", p.links.map(weblink).join(" | "))

// ---------- body, fixed order ----------
#section(L.summary, "contact")
#line("body", "section_heading", rich(V.summary))
#context {
  let w = (21 - T.page.margin_cm.left - T.page.margin_cm.right) * 1cm
  let size(x) = measure(block(width: w, styled("body", x))).height
  if size(rich(V.summary)) > size([A \ A \ A \ A]) - 1pt [#metadata(true) <long-summary>]
}

#section(L.skills, "body")
#for (i, g) in V.skills.enumerate() {
  let s = M.skills.at(g)
  line("body", if i == 0 { "section_heading" } else { "body" })[*#s.label:* #rich(s.items.join(", "))]
}

#section(L.experience, "body")
#for (i, role) in M.experience.filter(r => r.id in V.experience).enumerate() {
  let picked = V.experience.at(role.id).map(id => find(role.bullets, id))
  entry(role, if i == 0 { "section_heading" } else { "bullet" }, first: i == 0, picked: picked)
  if i == 0 { context [#metadata(here().page()) <first-role>] }
}

#if V.education.len() > 0 {
  section(L.education, "bullet")
  for (i, id) in V.education.enumerate() {
    entry(find(M.education, id), if i == 0 { "section_heading" } else { "job_meta" }, first: i == 0)
  }
}

#if V.projects.len() > 0 {
  section(L.projects, "job_meta")
  for (i, id) in V.projects.enumerate() {
    let pr = find(M.projects, id)
    entry(pr, if i == 0 { "section_heading" } else { "bullet" }, first: i == 0, picked: pr.bullets)
  }
}

#if V.certifications.len() > 0 {
  section(L.certifications, "job_meta")
  for (i, id) in V.certifications.enumerate() {
    line("body", if i == 0 { "section_heading" } else { "body" }, rich(M.certifications.at(id)))
  }
}

#section(L.languages, "body")
#line("body", "section_heading", rich(M.languages.join(" | ")))
#context [#metadata((page: here().page(), y: here().position().y / 1pt)) <end>]

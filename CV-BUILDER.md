# CV-BUILDER.md

Specification for building the CV. Follow it exactly. Every value is final: do not substitute, average or "improve" it.

---

## 1. Goal

Produce an error-free, easy-to-read, truthful CV that gets shortlisted.

- **Target roles:** data engineering and data lead roles in Portugal and the wider European market.
- **Reader 1, recruiter:** skims for a few seconds. Must find title, employer, dates and matching skills without effort.
- **Reader 2, hiring manager:** reads closely. Must find specific, verifiable results.
- **Reader 3, ATS:** must extract all text in the correct order.

**When rules conflict, the higher one wins:**

1. Truth
2. Instructions in the application form
3. Text extraction (ATS)
4. Readability
5. Relevance to the job post
6. Visual design

---

## 2. Hard rules

### Always

- Use only facts supplied by the candidate.
- Write `[MISSING: what is needed]` when a fact or number is absent, then ask for it.
- Mark estimates with "approximately".
- Use the real job title held in each role.
- Match the job post's wording when it is true of the candidate.

### Never

- Invent or inflate a number, tool, title, date, team size or level of ownership.
- Export a final file that still contains `[MISSING: ...]`.
- Claim sole ownership of work that was assigned, directed or shared.
- Add keywords the candidate cannot discuss in an interview.
- Hide text or stuff keywords.

---

## 3. Design tokens

```yaml
page:
  size: A4               # 210 x 297 mm
  orientation: portrait
  margin_cm: {top: 1.0, right: 1.0, bottom: 1.0, left: 1.0}
  columns: 1
  max_pages: 2
  background: "#FFFFFF"

font:
  family: XCharter       # Charter, one family for the whole document; files in fonts/
  fallback: Libertinus Serif  # built into Typst, only if fonts/ is missing
  docx_family: Cambria   # DOCX only: Word does not have Charter
  weights: [regular, bold]

color:
  text: "#1A1A1A"        # 17.4:1 on white
  muted: "#444444"       # 9.7:1 on white
  accent: "#183B5B"      # 11.6:1 on white, dark navy

styles:                  # size and spacing in pt
  name:            {size: 22,   weight: bold,    color: accent, before: 0,  after: 2, line: 1.0}
  headline:        {size: 12,   weight: bold,    color: text,   before: 0,  after: 4, line: 1.0}
  contact:         {size: 10,   weight: regular, color: muted,  before: 0,  after: 0, line: 1.15}
  section_heading: {size: 13,   weight: bold,    color: accent, before: 3,  after: 1, line: 1.0}
  job_title:       {size: 11.5, weight: bold,    color: text,   before: 0,  after: 0, line: 1.0}
  job_meta:        {size: 10.5, weight: regular, color: muted,  before: 1,  after: 3, line: 1.0}
  body:            {size: 10.5, weight: regular, color: text,   before: 0,  after: 2, line: 1.04}
  bullet:          {size: 10.5, weight: regular, color: text,   before: 0,  after: 2, line: 1.04}

section_rule:            # thin line under each section heading
  weight: 0.5            # pt
  color: accent
  gap: 2                 # pt between heading and line

bullet_list:
  glyph: "•"             # U+2022 set in the CV font
  indent_cm: 0.5
  hanging_cm: 0.5
  levels: 1

alignment: left          # ragged right, never justified
header_alignment: center # name, headline and contact lines: left or center
```

**Usage**

- Accent colour: name, section headings and the line under them only.
- Section line: full text width, under section headings only. Never under the name or job titles.
- First `job_title` after a section heading: `before: 0`.
- One design for every CV. Never change colour, font or spacing for a single company or job.
- Too long? Cut content. Never reduce font size, margins or spacing.

---

## 4. Page topology

One vertical reading path. Everything below the header starts on the left edge; the header follows `header_alignment`.

```
PAGE 1
┌──────────────────────────────────────────────┐
│ FULL NAME                                    │  name
│ Target Title | Specialisation                │  headline
│ City, Country | Relocating to City, Country  │  contact
│ +000 000 000 000 | name@email.com            │  contact
│ linkedin.com/in/... | github.com/...         │  contact
│                                              │
│ Professional Summary                         │  section_heading
│ ──────────────────────────────────────────── │  section_rule, under every section heading
│ 3 lines                                      │  body
│                                              │
│ Technical Skills                             │  section_heading
│ Group: item, item, item                      │  body, 4-6 lines
│                                              │
│ Professional Experience                      │  section_heading
│ Job Title                                    │  job_title
│ Company, City, Country | MMM YYYY – Present  │  job_meta
│ • Strongest result                           │  bullet
│ • ...                                        │
└──────────────────────────────────────────────┘
PAGE 2
┌──────────────────────────────────────────────┐
│ Earlier roles, same block pattern            │
│ Education                                    │
│ Selected Projects (optional)                 │
│ Certifications                               │
│ Languages                                    │
└──────────────────────────────────────────────┘
```

**Order is fixed:** Header → Summary → Skills → Experience → Education → Projects → Certifications → Languages.

**Pagination**

- Page 1 holds the header, summary, skills and the complete current role.
- Keep each job title, its meta line and its first two bullets together.
- Page 2 is at least half full. If it is not, cut to one page.
- Omit an empty section with its heading.

---

## 5. Sections

### 5.1 Header

- Place it in the document body, never in the page header.
- **Headline:** target job title from the post, then specialisation. Example: `Data Engineer | Azure Data Platform`.
- Use a title in the headline only if real experience supports it.
- **Location:** city and country. Add `Relocating to Lisbon, Portugal` only when accurate.
- One phone number with country code, one professional email.
- Links are written as visible text without `https://`, and are clickable.
- GitHub or portfolio only if relevant and maintained.
- **Leave out:** photo, full address, date of birth, age, gender, marital status, religion, national ID, salary expectations, the words "Curriculum Vitae".

### 5.2 Professional Summary

- Three lines maximum, written as fragments without pronouns.
- Line 1: who (title, years, domain). Line 2: specialisation. Line 3: strongest verified outcome.
- Must say more than the headline. No adjectives about personality.

### 5.3 Technical Skills

- 4 to 6 labelled groups, 3 to 6 items each. Bold label, regular items, comma-separated.
- Order groups and items by importance in the job post.
- Default groups: `Languages`, `Data Engineering`, `Cloud and Infrastructure`, `Databases and Warehousing`, `Monitoring and DevOps`.
- Use official product names: `Azure Data Factory`, not `ADF`.
- No levels, bars, stars, percentages or soft skills.

### 5.4 Professional Experience

- Reverse chronological.
- Block: job title on line 1. Company, city, country and dates on line 2.
- Contract role: `Employer (client: Client Name), City, Country | MMM YYYY – MMM YYYY`.
- Unusual title: keep the real one and add the standard equivalent in brackets: `Data Tech Lead (Lead Data Engineer)`. Only if equivalent.
- Promotion at the same company: separate block for each title, so progression is visible.
- Bullets per role: current 4–5, previous 3–4, older 1–2.
- Name the technologies inside the bullets. No separate "Technologies" line.
- Gap: one neutral line, only if the candidate wants it shown.

### 5.5 Education

- `Degree, Field` in `job_title`; `Institution, City, Country | YYYY` in `job_meta`.
- Relevant coursework: one line, up to 5 subjects, only if the post asks for that knowledge and experience does not already prove it.
- Move above Experience only for student or academic applications.

### 5.6 Selected Projects (optional)

- Include only if it proves a required skill that Experience does not.
- Maximum 2. Name, one-line purpose, one result bullet, public link if available.

### 5.7 Certifications

- One line each: `Exact Certification Name, Issuer | YYYY`.
- Completed and valid only. Most relevant first, maximum 6.

### 5.8 Languages

- One line: `English: C1 | French: C1 | Arabic: Native`.
- Honest CEFR levels: A1, A2, B1, B2, C1, C2 or Native.

---

## 6. Bullets

### Formula

**XYZ:** Achievement (X) + measurable result (Y) + engineering action (Z).

> Reduced monthly Azure infrastructure costs by approximately €1,400 by automating scheduled shutdowns of idle resources.

**No number available:** Action → Scope → Result.

> Built Azure monitoring for [N] pipelines, giving operations staff earlier warning of failed loads.

### Rules

- Start with a strong, plain verb. The first 3 to 5 words carry the achievement.
- One idea per bullet. Two lines maximum, about 180 characters.
- Every bullet answers "so what?".
- State the result in words a non-technical recruiter understands. Put the tool name in the method.
- Every bullet in the two most recent roles has a result. At least half have a number.
- **First bullet:** strongest and most relevant to the post.
- **Last bullet:** second strongest. Never end a role on filler.
- Never use: `Responsible for`, `Worked on`, `Helped with`, `Involved in`, `Tasks included`.

### Evidence to look for

| Dimension | Show |
|---|---|
| Scale | Pipelines, systems, records, users |
| Cost | Infrastructure savings |
| Performance | Processing time, data delay |
| Reliability | Availability, incidents, monitoring, SLA |
| Architecture | Data models, integration patterns, platform design |
| Automation | Manual work replaced |
| Ownership | Problem found, decision made, solution delivered |
| Leadership | Team size, mentoring, hiring, standards, stakeholders, delivery |

### Leadership and teamwork

- Lead roles must show scope: team size, decisions made, stakeholders, delivery responsibility.
- Prove teamwork through an action with named groups. Never claim it as a trait.
- Company values and leadership principles are shown through results, never named.

**Match the verb to the real level of ownership**

| Real involvement | Verb |
|---|---|
| Decided and was accountable | Led, Owned, Directed |
| Designed it | Designed, Architected |
| Built it | Built, Developed, Automated, Migrated |
| Organised people around it | Coordinated |
| Was one of several | Contributed to, Co-developed |

### Rewrite patterns

| Weak | Strong |
|---|---|
| Responsible for Azure infrastructure and cloud cost optimization. | Reduced monthly Azure costs by approximately €1,400 by automating shutdowns of idle resources. |
| Developed pipelines. | Built [N] Python pipelines processing [verified volume] records per day for [business use]. |
| Managed a team. | Led [N] data engineers, setting code review standards and approving architecture decisions. |
| Good communication skills. | Coordinated with data and operations teams to deliver [change] without disrupting [service]. |

---

## 7. Emphasis

- **Bold in running text:** the result phrase only, 2 to 6 words, for example `**approximately €1,400**`.
- Maximum one bold phrase per bullet and two per role.
- Never bold tool names, verbs or whole bullets.
- No italics, underline, highlighting, letter-spacing or all-caps text. Links are not underlined.

---

## 8. Language and consistency

- No personal pronouns: no I, my, me, we, our.
- **Tense:** present for ongoing duties in the current role; past for completed results and all earlier roles.
- **Spelling:** British English. Keep the job post's spelling for exact keywords.
- **Dates:** `MMM YYYY – MMM YYYY`, en dash with spaces, `Present` for the current role. Education and certifications show the year only. Months: Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Oct, Nov, Dec.
- **Numbers:** digits always. `€1,400`, `28%`, `6 h`, `45 min`, `3 engineers`.
- Precision only as measured: `28%`, not `27.43%`.
- **Acronyms:** expand at first use: `Extract, Transform, Load (ETL)`. Not needed for SQL, API or product names.
- No internal project names or company jargon without a plain description.
- All bullets end with a full stop. Headings, titles and meta lines do not.
- Separator: ` | ` everywhere. No other symbols.
- No repeated facts between sections, except keywords proven in Experience.
- **Banned words:** passionate, results-driven, dynamic, motivated, exceptional, outstanding, expert, guru, ninja, team player, detail-oriented, proven track record, leverage, utilise, spearheaded, synergy.
- Every CV is in English, whatever the language of the job post.

---

## 9. Tailoring to a job post

1. Extract the exact job title and the 8 to 12 most important requirements from the required and preferred qualifications.
2. Label each one: **proven**, **partly true** or **missing**.
3. Use proven keywords in Technical Skills **and** in at least one Experience bullet.
4. Describe partly true ones exactly as they are. Leave missing ones out and report them to the candidate.
5. Align the headline, summary, skills order and top bullets with the post.
6. Reorder and cut. Do not change facts between versions.
7. List the proven keywords under `keywords:` in the version file, spelled as in the post. The build checks each one. Never list a missing one.

Keep every fact in `master/base.yaml`, and save one version file per application.

**Profiles:** one per type of job. Start each application from the base version of the closest profile.

| Profile | Shows | Never shows |
|---|---|---|
| `data-engineer` | Modern data stack | Talend, MuleSoft or other low-code integration tools |
| `data-integration` | Talend and MuleSoft, supported by Python, SQL and Azure | |
| `data-science` | Models first, then the data platform | Talend, MuleSoft |
| `backend-python` | Services, automation and delivery | Talend, MuleSoft |

Leaving a tool out is allowed. Presenting its work as done with another tool is not.

---

## 10. File construction (Typst)

### Files

| File | Holds | Edit it to |
|---|---|---|
| `CV-BUILDER.md` | Rules and design tokens | Change the design (section 3) |
| `master/base.yaml` | Every fact, once: roles, dates, numbers, certificates, tools and where they were used | Add or correct facts |
| `master/<profile>.yaml` | The sentences and skills one type of CV may use | Improve wording |
| `versions/*.yaml` | Profile, headline, summary and selection for one CV | Tailor to a job post |
| `cv.typ` | Page template | Change the structure |
| `fonts/` | Charter font files and licence | Never |
| `words.txt` | Names and tools the spelling check accepts, one per line, exact capitals | Accept a correct word |
| `build.py` | Build and automatic checks | Rarely |
| `tests/` | Tests of the checks, on an invented person | Add a case when a check changes |

### Rules

- **Base:** facts live only in `master/base.yaml`. `fact:` holds the plain truth and is never printed. `say:` holds the sentence most CVs use.
- **Profile:** lists the ids of the facts it tells. An id alone uses the shared sentence; an id with text uses that text. Write one only when the wording must differ. `pipelines/short` is a second wording of `pipelines`. A profile never holds a title, date, employer or number that is not in the base.
- **Version:** selects and orders the sentences of one profile. It never adds a fact.
- **Tools:** the base says where each one was used. `only:` lists the profiles that may name it; an empty list means none.
- The template reads the tokens directly from section 3 of this file. Never write a size, colour or spacing value in `cv.typ`.
- A fact awaiting the candidate's confirmation carries a `confirm:` question. Remove that line once confirmed.
- **Draft** builds show missing and unconfirmed items in red. **Final** builds refuse to run while any remain.
- A page 2 that is less than half full gives a warning, not a block.
- Use real headings and lists, so the PDF is tagged.
- Turn off hyphenation, ligatures and justification.
- Keep each job title, its meta line and its first two bullets in one unbreakable block.
- Set the document language, author and title.

### Automatic checks

Every build runs these. Items under "To fix" block a final build; warnings do not.

| Check | Blocks a final build when |
|---|---|
| Facts | Something is `[MISSING: ...]` or has a `confirm:` question |
| Layers | A profile sets a base value, has a fact, certificate or skill that is not in the base, a sentence names a number or known tool that its fact does not, or a tool appears in a CV that `only:` does not allow |
| Ids | An id is used twice, or a version uses one that is not in its profile |
| Proof | A number in the summary is not in the profile, or the years differ from `years` (warning if a skill has no bullet or certificate) |
| Keywords | A keyword of the post is not proven in a bullet (warning if only the skills lack it) |
| Spelling | A word is unknown in British English and not in `words.txt` |
| Wording | A banned word, pronoun or duty phrase appears, or a bullet has no full stop |
| Length | A bullet is over two lines, the summary over three, or the CV over two pages |
| Numbers | Fewer than half the bullets of the two latest roles have one |
| Format | Dates, role order, phone, email, links or skill group sizes break the rules |
| Design | The font is wrong, a text colour has contrast under 7:1, or the current role leaves page 1 |
| Text extraction | Sections do not come out of the PDF in order |

They do not judge truth, grammar or relevance. Read the CV before sending it.

### Output

- **Send:** PDF by default. DOCX only when the form or recruiter asks for it.
- **DOCX:** generated from the same data and tokens. Never edit it by hand; fix the data and rebuild.
- **Name:** `Firstname-Lastname-Job-Title-CV.pdf`. **Size:** under 2.5 MB.
- **Place:** `output/<version>/`.

### Commands

```
python3 build.py data-engineer            # draft PDF
python3 build.py data-engineer --final    # PDF to send
python3 build.py data-engineer --final --docx   # PDF and DOCX
```

**Do not use:** tables, columns, text boxes, headers, footers, page numbers, images, icons, charts, skill bars, borders, shading, emoji, or any line other than the section line.

---

## 11. Build workflow

1. **Collect:** master facts and the job post.
2. **Map:** requirements to evidence (section 9).
3. **Ask:** list every missing fact in one message.
4. **Write:** Experience first, then Skills, Summary and Headline.
5. **Cut:** remove anything that does not support the target role.
6. **Build:** run `build.py`, first as a draft, then with `--final`.
7. **Verify:** run section 12 on the exported file.
8. **Deliver:** PDF, DOCX if requested, and a short list of missing requirements.

---

## 12. Acceptance checks

Deliver only when every item passes.

**Truth**
- [ ] Every number, title, date and tool was supplied by the candidate
- [ ] No `[MISSING: ...]` or placeholder remains
- [ ] Verbs match real ownership
- [ ] Titles and dates match LinkedIn

**Content**
- [ ] Headline matches the target title truthfully
- [ ] Proven keywords appear in Skills and in a bullet
- [ ] Two most recent roles: every bullet has a result, at least half have a number
- [ ] Strongest bullet is first in every role
- [ ] No pronouns, banned words or duty phrases

**Scan**
- [ ] Headings, job titles and first words alone tell the career story
- [ ] Title, employer and dates are on the left for every role
- [ ] No more than two bold phrases per role
- [ ] No bullet longer than two lines

**Design**
- [ ] A4, one column, 1 cm margins, one or two pages
- [ ] Charter only (Cambria in the DOCX), at the exact token sizes and colours
- [ ] Thin line under every section heading and nowhere else
- [ ] Same spacing between all roles
- [ ] Page 1 contains the complete current role; page 2 is at least half full

**File**
- [ ] Text copied from the PDF into a plain editor keeps the correct order, and bullets appear as `•`
- [ ] Links open; phone and email are correct
- [ ] Zero spelling or grammar errors, checked by tool and by a person
- [ ] File name and size are correct
- [ ] Fields auto-filled by the application form were reviewed

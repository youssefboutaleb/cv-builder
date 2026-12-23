# CV project

Typst project that builds my CV in tailored versions from one set of facts.

@CV-BUILDER.md

`CV-BUILDER.md` is the only source for writing and design rules. Follow it exactly. If a request conflicts with it, say so before acting.

## Where things go

- `master/base.yaml`: every fact, once, with its shared sentence. The only place facts are written.
- `master/<profile>.yaml`: the facts one type of CV tells, its own wordings and its skills: `data-engineer`, `data-integration`, `data-science`, `backend-python`.
- `versions/<name>.yaml`: profile, headline, summary and selection for one CV.
- `jobs/<name>.md`: the job post, with the same `<name>` as its version.
- `private/`: my old CVs and notes. Ignored by git. Read it, never commit or quote it in a commit.
- `words.txt`: names and tools the spelling check accepts.
- `cv.typ`, `build.py`: template and checks. Change them only when I ask.

## Facts

- Never invent, estimate or round a fact. Write `[MISSING: ...]` and ask me.
- Never delete a `confirm:` line until I have answered that question in this conversation.
- If my old CV, LinkedIn or answers disagree, show me both values and ask.
- Do not soften bad news: tell me plainly when I do not fit a job post or when a bullet is weak.

## Commands

    source .venv/bin/activate
    python3 build.py <version>                  # draft
    python3 build.py <version> --final          # PDF to send
    python3 build.py <version> --final --docx   # PDF and DOCX
    python3 -m unittest discover tests          # after any change to build.py, cv.typ or CV-BUILDER.md

After any change to facts, a version, the template or the tokens, build the affected versions, fix what the script reports and look at the PDF pages before saying it is done.

## Git

- Work on `main`. One commit per logical change, message in the imperative: `Add Wipro version`.
- Show me the diff of `master/` before committing it.
- Push only when I ask. The repository is public: anyone can read what is committed, including `master/`.
- Never commit `output/`, `private/` or `examples/` (other people's CVs).

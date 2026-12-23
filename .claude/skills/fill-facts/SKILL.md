---
name: fill-facts
description: Fill the missing and unconfirmed facts in master/base.yaml from my old CV and a short interview. Use when I want to complete, correct or add CV facts.
---

1. Build every base version (`data-engineer`, `data-integration`, `data-science`, `backend-python`) to list what is open.
2. Read everything in `private/` and compare it with `master/base.yaml` in both directions:
   - **Open items:** the value found for each one.
   - **Not in the master file:** every job, result, skill, certificate or project that `private/` has and `master/base.yaml` does not.
   - **Contradictions:** every title, date, number or employer that differs between two sources. Show both values, never choose.
3. Show me one table per group, with the source file of each value. Ask me to approve. Do not write anything yet.
4. Ask for what is still missing with the question dialog, 4 at a time, with options from my own CVs, most valuable first: measurable results of the two latest roles, then dates, then the rest.
5. For each skill the build reports without proof, ask where I used it at work. If only in a course, keep the certificate and remove the skill.
6. For each result, ask what changed, by how much, how I know the number, and what I did myself.
7. If I have no number, offer the Action → Scope → Result form. Never suggest a number.
8. Write approved facts to `master/base.yaml` (`fact:`, then `say:`), correct the profiles that use their own wording, and remove only the `confirm:` lines I answered.
9. Rebuild the base versions, view the pages and report what is still open.

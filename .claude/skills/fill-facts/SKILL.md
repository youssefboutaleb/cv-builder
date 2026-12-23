---
name: fill-facts
description: Fill the missing and unconfirmed facts in master.yaml from my old CV and a short interview. Use when I want to complete, correct or add CV facts.
---

1. Run `python3 build.py data-engineer` and `python3 build.py data-integration` to list what is open.
2. Read everything in `private/` and compare it with `master.yaml` in both directions:
   - **Open items:** the value found for each one.
   - **Not in the master file:** every job, result, skill, certificate or project that `private/` has and `master.yaml` does not.
   - **Contradictions:** every title, date, number or employer that differs between two sources. Show both values, never choose.
3. Show me one table per group, with the source file of each value. Ask me to approve. Do not write anything yet.
4. Ask for what is still missing, at most 5 questions at a time, most valuable first: measurable results of the two latest roles, then dates, then the rest.
5. For each skill the build reports without proof, ask where I used it at work. If only in a course, keep the certificate and remove the skill.
6. For each result, ask what changed, by how much, how I know the number, and what I did myself.
7. If I have no number, offer the Action → Scope → Result form. Never suggest a number.
8. Write approved facts to `master.yaml` and remove only the `confirm:` lines I answered.
9. Rebuild both versions, view the pages and report what is still open.

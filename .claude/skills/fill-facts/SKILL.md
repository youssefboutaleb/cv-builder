---
name: fill-facts
description: Fill the missing and unconfirmed facts in master.yaml from my old CV and a short interview. Use when I want to complete, correct or add CV facts.
---

1. Run `python3 build.py data-engineer` and `python3 build.py data-integration` to list what is open.
2. Read everything in `private/`. For each open item, note the value found and the file it came from.
3. Show me a table: item, value found, source. Ask me to approve it. Do not write anything yet.
4. Ask for what is still missing, at most 5 questions at a time, most valuable first: measurable results of the two latest roles, then dates, then the rest.
5. For each result, ask what changed, by how much, how I know the number, and what I did myself.
6. If I have no number, offer the Action → Scope → Result form. Never suggest a number.
7. Write approved facts to `master.yaml` and remove only the `confirm:` lines I answered.
8. Rebuild both versions, view the pages and report what is still open.

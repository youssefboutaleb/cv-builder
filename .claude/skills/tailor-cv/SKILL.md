---
name: tailor-cv
description: Create a CV version for one job post. Use when I give a job post, a job link or a file in jobs/ and want a CV for it.
argument-hint: "[file in jobs/, or paste the job post]"
---

Job post: $ARGUMENTS

1. Save the post as `jobs/<company>-<role>.md` if it is not there yet. If it cannot be read, ask me to paste it.
2. Extract the exact job title and the 8 to 12 most important requirements.
3. Show me a table: requirement, status (proven, partly true, missing), evidence from `master/base.yaml`.
4. Give an honest verdict: strong fit, possible fit or poor fit, with the reason. If it is poor, stop and ask whether to continue.
5. Choose the closest profile and copy its base version to `versions/<company>-<role>.yaml`. Change only the headline, summary, skills, bullet selection and order. Add `keywords:` with the exact wording of the requirements marked proven, 5 to 10 of them.
6. If the post needs a different wording of a bullet, add it to the profile as `fact/short-name`, with the same facts. Never add a tool the profile leaves out.
7. Build the draft, fix every reported problem and view the pages. Add a word to `words.txt` only after checking its official spelling.
8. Show me the headline, summary, top bullets and missing requirements. After my approval, build with `--final`. Add `--docx` only if the application asks for it.

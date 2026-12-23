# CV builder

## Set up once (Ubuntu)

```
sudo apt install python3-venv poppler-utils fonts-liberation gh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 build.py data-engineer
```

Liberation Sans stands in for Arial and has the same letter widths.

## Put it on GitHub (private)

```
git init -b main
git add .
git commit -m "Start CV project"
gh auth login
gh repo create cv --private --source=. --push
```

## Daily use

1. Put old CVs in `private/` (never uploaded).
2. Start `claude` in this folder.
3. `/fill-facts` completes `master.yaml`.
4. `/tailor-cv jobs/company-role.md` makes a CV for one job.

Finished files are in `output/<version>/`. Each push to GitHub also builds the drafts; download them from the Actions tab.

Live preview: open `cv.typ` in VS Code with the Tinymist extension.

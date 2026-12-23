"""Tests of the checks in build.py, on an invented person. Run: python3 -m unittest discover tests

Each case changes one thing in a CV that passes, and says what the build must report.
"""
import contextlib, copy, functools, io, shutil, sys, tempfile, unittest
from pathlib import Path

import phunspell, yaml

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "tests" / "sample"
sys.path.insert(0, str(ROOT))
import build

phunspell.Phunspell = functools.cache(phunspell.Phunspell)    # load the dictionary once, not for every case
phunspell.Phunspell("en_GB")


def bullet(m, role, n, text):
    m["experience"][role]["bullets"][n]["text"] = text


# name: (change, text the report must contain)
BLOCKS = {
    # ids
    "bullet id used twice": (lambda v, m: m["experience"][0]["bullets"].append({"id": "a", "text": "Other."}), "lead: bullet 'a' is in the master file twice"),
    "role id used twice": (lambda v, m: m["experience"].append(m["experience"][0]), "Role 'lead' is in the master file twice"),
    "unknown bullet": (lambda v, m: v["experience"]["lead"].append("zzz"), "lead: bullet 'zzz' is not in the master file"),
    "unknown role": (lambda v, m: v["experience"].update(ghost=["a"]), "Role 'ghost' is not in the master file"),
    "unknown skill group": (lambda v, m: v["skills"].append("zzz"), "Skill group 'zzz' is not"),
    "unknown certification": (lambda v, m: v["certifications"].append("zzz"), "Certification 'zzz' is not"),
    # facts
    "missing fact": (lambda v, m: m["person"].update(phone="[MISSING: phone]"), "Missing (1)"),
    "unconfirmed fact": (lambda v, m: m["experience"][1]["bullets"][0].update(confirm="Sure?"), "To confirm (1)"),
    "years differ from the master file": (lambda v, m: v.update(summary=v["summary"].replace("8 years", "12 years")), "Summary says 12 years"),
    "years not in the master file": (lambda v, m: m["person"].pop("years"), "says nothing"),
    "summary number nobody recorded": (lambda v, m: v.update(summary=v["summary"].replace("45 min", "20 min")), "Summary number '20'"),
    # keywords
    "keyword without proof": (lambda v, m: v["keywords"].append("Snowflake"), "Keyword 'Snowflake': no bullet"),
    "keyword is a different form": (lambda v, m: v["keywords"].append("batch pipeline"), "Keyword 'batch pipeline'"),
    "keyword inside a longer word": (lambda v, m: v["keywords"].append("Fab"), "Keyword 'Fab'"),
    # writing
    "spelling mistake": (lambda v, m: bullet(m, 1, 1, "Devloped 3 reports in Python."), "Spelling: 'Devloped'"),
    "American spelling": (lambda v, m: bullet(m, 1, 1, "Changed the color of 3 reports."), "Spelling: 'color'"),
    "banned word": (lambda v, m: v.update(summary="Passionate data engineer."), "Banned word: passionate"),
    "pronoun": (lambda v, m: bullet(m, 0, 1, "Lead my 4 engineers."), "Pronoun: my"),
    "duty phrase": (lambda v, m: bullet(m, 0, 1, "Responsible for 4 engineers."), "remove 'responsible for'"),
    "no full stop": (lambda v, m: bullet(m, 0, 1, "Lead 4 engineers"), "no full stop"),
    "two bold phrases in a bullet": (lambda v, m: bullet(m, 0, 1, "Lead **4** data **engineers**."), "more than one bold phrase"),
    "too few numbers": (lambda v, m: [bullet(m, 1, n, f"Moved {x} reports.") for n, x in enumerate(["sales", "stock"])], "Data Engineer: fewer than half"),
    "same bullet twice": (lambda v, m: bullet(m, 2, 0, m["experience"][1]["bullets"][0]["text"]), "same bullet appears twice"),
    # format
    "phone without country code": (lambda v, m: m["person"].update(phone="555 010 234"), "Phone:"),
    "bad email": (lambda v, m: m["person"].update(email="alex.martin"), "Email address"),
    "link with https": (lambda v, m: m["person"].update(links=["https://github.com/alexmartin"]), "write it without https://"),
    "skill group too small": (lambda v, m: m["skills"]["l"].update(items=["Python", "SQL"]), "Languages: 2 items"),
    "date in another format": (lambda v, m: m["experience"][1].update(meta="Contoso, Braga, Portugal | 09/2020 - 02/2024"), "write dates as"),
    "roles in the wrong order": (lambda v, m: m["experience"].reverse(), "newest first"),
    # layout
    "bullet over two lines": (lambda v, m: bullet(m, 0, 1, "Lead 4 data engineers " + "and agree plans with teams " * 12 + "weekly."), "longer than two lines"),
    "summary over three lines": (lambda v, m: v.update(summary="Data engineer in retail and logistics. " * 12), "Summary is longer"),
    "more than two pages": (lambda v, m: m["education"][0].update(title="Degree\n\n" * 90), "maximum 2"),
}
WARNS = {
    "skill without proof": (lambda v, m: m["skills"]["d"]["items"].append("Apache Kafka"), "Kafka"),
    "keyword only in a bullet": (lambda v, m: None, "Keyword 'code review': in a bullet but not in Technical Skills"),
}


class Builds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.dir = Path(tmp.name)
        for f in ("cv.typ", "CV-BUILDER.md"):
            shutil.copy(ROOT / f, cls.dir)
        (cls.dir / "words.txt").write_text((ROOT / "words.txt").read_text("utf-8") + (SAMPLE / "words.txt").read_text("utf-8"), "utf-8")
        (cls.dir / "versions").mkdir()
        cls.v = yaml.safe_load((SAMPLE / "version.yaml").read_text("utf-8"))
        cls.m = yaml.safe_load((SAMPLE / "master.yaml").read_text("utf-8"))
        old = build.HERE
        build.HERE = cls.dir
        cls.addClassCleanup(setattr, build, "HERE", old)

    def run_build(self, change, *flags):
        """Build the sample after one change. Returns the report and whether a PDF came out."""
        v, m = copy.deepcopy(self.v), copy.deepcopy(self.m)
        change(v, m)
        for path, data in (("versions/s.yaml", v), ("master.yaml", m)):
            (self.dir / path).write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), "utf-8")
        shutil.rmtree(self.dir / "output", ignore_errors=True)
        text, argv = io.StringIO(), sys.argv
        sys.argv = ["build.py", "s", *flags]
        try:
            with contextlib.redirect_stdout(text):
                build.main()
        except SystemExit as e:
            text.write(str(e))
        finally:
            sys.argv = argv
        return text.getvalue(), sorted(p.name for p in self.dir.glob("output/s/*"))

    def test_good_cv_passes(self):
        report, files = self.run_build(lambda v, m: None, "--final", "--docx")
        self.assertNotIn("To fix", report)
        self.assertEqual(files, ["Alex-Martin-Data-Engineer-CV.docx", "Alex-Martin-Data-Engineer-CV.pdf"])

    def test_problems_block_the_final_build(self):
        for name, (change, expected) in BLOCKS.items():
            with self.subTest(name):
                report, files = self.run_build(change, "--final")
                self.assertIn(expected, report)
                self.assertEqual(files, [], "a file was built")

    def test_warnings_do_not_block(self):
        for name, (change, expected) in WARNS.items():
            with self.subTest(name):
                report, files = self.run_build(change, "--final")
                self.assertIn(expected, report.split("Warnings", 1)[-1])
                self.assertEqual(len(files), 1)

    def test_draft_shows_open_facts(self):
        report, files = self.run_build(lambda v, m: m["person"].update(phone="[MISSING: phone]"))
        self.assertIn("Missing (1)", report)
        self.assertEqual(files, ["Alex-Martin-Data-Engineer-CV-DRAFT.pdf"])


if __name__ == "__main__":
    unittest.main()

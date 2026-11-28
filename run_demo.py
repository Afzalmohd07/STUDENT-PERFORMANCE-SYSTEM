"""
Runs scripted demo sessions and saves the real console output (typed inputs echoed)
to evidence/*.txt. students.csv is never modified: sessions use a temporary copy.

Run:  python run_demo.py
"""
import builtins
import os
import shutil
import tempfile
import io

import afzal_capstone as app

SESSIONS = {
    "session1_normal_use": [
        "2",                                             # display all students
        "1", "111", "Neha Iyer", "75", "80", "85",       # add a student
        "3", "neha",                                     # search by name
        "4", "111", "", "90", "", "",                    # update Python marks only
        "6",                                             # results and rankings
        "5", "111", "y",                                 # delete with confirmation
        "9",
    ],
    "session2_invalid_inputs": [
        "abc",                                           # invalid menu choice
        "1", "abc", "-3", "101",                         # bad roll numbers, then duplicate roll
        "1", "112", "", "Asha123", "Asha Rao",           # empty / invalid name
        "abc", "101", "-5", "85.5", "100",               # Python marks: text, too high, negative, decimal, ok
        "0", "",                                         # Maths boundary 0, then English empty -> retry
        "100",
        "4", "999",                                      # update unknown roll
        "5", "xyz", "999",                               # delete: non-numeric, unknown
        "3", "   ",                                      # empty search
        "3", "zzzz",                                     # no match
        "3", "999",                                      # unknown roll
        "9",
    ],
    "session3_analysis": ["6", "7", "8", "9"],
}


def run(answers):
    answers = iter(answers)
    out = io.StringIO()
    real_print = builtins.print

    def fake_input(prompt=""):
        try:
            value = next(answers)
        except StopIteration:
            raise EOFError
        out.write(prompt + value + "\n")
        return value

    def fake_print(*args, **kwargs):
        kwargs.setdefault("file", out)
        real_print(*args, **kwargs)

    real_input = builtins.input
    builtins.input, builtins.print = fake_input, fake_print
    try:
        app.main()
    finally:
        builtins.input, builtins.print = real_input, real_print
    return out.getvalue()


if __name__ == "__main__":
    os.makedirs("evidence", exist_ok=True)
    work = tempfile.mkdtemp()
    for name, answers in SESSIONS.items():
        app.STUDENT_FILE = os.path.join(work, "students.csv")
        shutil.copy("students.csv", app.STUDENT_FILE)
        app.CHART_DIR = "charts"
        text = run(answers)
        with open(f"evidence/{name}.txt", "w", encoding="utf-8") as f:
            f.write(text)
        print(f"saved evidence/{name}.txt ({len(text.splitlines())} lines)")
    shutil.rmtree(work)

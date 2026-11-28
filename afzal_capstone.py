"""
Student Performance Analysis System
===================================
Authors : Mohd Afzal (2601730346), Manav Chauhan (2601730375)
Guide   : Pinki Kumari
KR Mangalam University - B.Tech CSE (AI/ML), 2026-27

A menu-driven Python application to manage student records, store them in a CSV file,
calculate results and rankings with Pandas, and visualise performance with Matplotlib.

Run:  python afzal_capstone.py
"""

import csv
import os

import matplotlib

matplotlib.use("Agg")  # charts are saved as PNG files (works with or without a display)
import matplotlib.pyplot as plt
import pandas as pd

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------
STUDENT_FILE = "students.csv"
CHART_DIR = "charts"
FIELDS = ["roll", "name", "python", "maths", "english"]
SUBJECTS = ["python", "maths", "english"]
MAX_NAME = 40
MAX_ROLL = 999999
PASS_PERCENTAGE = 40


# --------------------------------------------------------------------------
# Validation helpers (raise ValueError with a clear message)
# --------------------------------------------------------------------------
def clean_roll(value):
    text = str(value).strip()
    if not (text.isascii() and text.isdigit()):
        raise ValueError("Roll number must be a positive whole number.")
    roll = int(text)
    if not 1 <= roll <= MAX_ROLL:
        raise ValueError(f"Roll number must be between 1 and {MAX_ROLL}.")
    return roll


def clean_name(value):
    name = " ".join(str(value).split())
    if not name:
        raise ValueError("Name cannot be empty.")
    if len(name) > MAX_NAME:
        raise ValueError(f"Name too long ({len(name)} characters). Maximum is {MAX_NAME}.")
    if not name[0].isalpha() or not all(ch.isalpha() or ch in " .'-" for ch in name):
        raise ValueError("Name may contain only letters, spaces, . ' and -.")
    return name


def clean_mark(value, subject="Marks"):
    text = str(value).strip()
    if not (text.isascii() and text.lstrip("-").isdigit()):
        raise ValueError(f"{subject} must be a whole number between 0 and 100.")
    mark = int(text)
    if not 0 <= mark <= 100:
        raise ValueError(f"{subject} must be between 0 and 100 (got {mark}).")
    return mark


# --------------------------------------------------------------------------
# File storage (CSV)
# --------------------------------------------------------------------------
def load_students(path=None):
    """Read all students from the CSV file. Returns [] if the file does not exist yet."""
    path = path or STUDENT_FILE
    if not os.path.exists(path):
        return []

    students, skipped, seen = [], 0, set()
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError(f"'{path}' has an unexpected header and cannot be read.")
        for row in reader:
            try:
                record = {
                    "roll": clean_roll(row["roll"]),
                    "name": clean_name(row["name"]),
                    "python": clean_mark(row["python"], "Python marks"),
                    "maths": clean_mark(row["maths"], "Maths marks"),
                    "english": clean_mark(row["english"], "English marks"),
                }
                if record["roll"] in seen:
                    raise ValueError("duplicate roll")
                seen.add(record["roll"])
                students.append(record)
            except (ValueError, TypeError, AttributeError):
                skipped += 1
    if skipped:
        print(f"Warning: {skipped} damaged or duplicate row(s) in '{path}' were skipped.")
    return students


def save_students(students, path=None):
    """Write all students to CSV via a temporary file so data is never half-written."""
    path = path or STUDENT_FILE
    temp = path + ".tmp"
    with open(temp, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(students)
    os.replace(temp, path)


# --------------------------------------------------------------------------
# Calculations
# --------------------------------------------------------------------------
def calculate(marks):
    """Return (total, percentage, grade) for a list of three subject marks."""
    total = sum(marks)
    percentage = round(total / 3, 2)

    if percentage >= 90:
        grade = "A+"
    elif percentage >= 80:
        grade = "A"
    elif percentage >= 70:
        grade = "B"
    elif percentage >= 60:
        grade = "C"
    elif percentage >= PASS_PERCENTAGE:
        grade = "D"
    else:
        grade = "F"
    return total, percentage, grade


# --------------------------------------------------------------------------
# Core student operations (no input/print, so they are easy to test)
# --------------------------------------------------------------------------
def find_student(students, roll):
    for student in students:
        if student["roll"] == roll:
            return student
    raise ValueError(f"Roll number {roll} not found.")


def add_student(students, roll, name, python, maths, english):
    roll = clean_roll(roll)
    if any(s["roll"] == roll for s in students):
        raise ValueError(f"Roll number {roll} already exists.")
    student = {
        "roll": roll,
        "name": clean_name(name),
        "python": clean_mark(python, "Python marks"),
        "maths": clean_mark(maths, "Maths marks"),
        "english": clean_mark(english, "English marks"),
    }
    students.append(student)
    return student


def update_student(students, roll, **changes):
    """Update name and/or marks. All values are validated before any is applied."""
    student = find_student(students, roll)
    new = {}
    for field, value in changes.items():
        if field == "name":
            new[field] = clean_name(value)
        elif field in SUBJECTS:
            new[field] = clean_mark(value, f"{field.capitalize()} marks")
        else:
            raise ValueError(f"Field '{field}' cannot be updated.")
    student.update(new)
    return student


def delete_student(students, roll):
    student = find_student(students, roll)
    students.remove(student)
    return student


def search_students(students, text):
    """Search by roll number (digits) or by part of the name."""
    text = str(text).strip()
    if not text:
        raise ValueError("Search text cannot be empty.")
    if text.isascii() and text.isdigit():
        return [find_student(students, int(text))]
    return [s for s in students if text.lower() in s["name"].lower()]


# --------------------------------------------------------------------------
# Analysis (Pandas)
# --------------------------------------------------------------------------
def build_dataframe(students):
    """DataFrame with total, percentage, grade and rank (equal totals share a rank)."""
    df = pd.DataFrame(students, columns=FIELDS)
    if df.empty:
        return df
    results = df[SUBJECTS].apply(lambda row: calculate(list(row)), axis=1, result_type="expand")
    df["total"], df["percentage"], df["grade"] = results[0], results[1], results[2]
    df["rank"] = df["total"].rank(method="min", ascending=False).astype(int)
    return df.sort_values(["rank", "name"]).reset_index(drop=True)


def subject_statistics(df):
    """Average, highest and lowest mark of every subject."""
    stats = pd.DataFrame({
        "average": df[SUBJECTS].mean().round(2),
        "highest": df[SUBJECTS].max(),
        "lowest": df[SUBJECTS].min(),
    })
    return stats


def generate_insights(df):
    stats = subject_statistics(df)
    top = df[df["rank"] == 1]
    insights = [
        f"Class size: {len(df)} students; class average percentage: {df['percentage'].mean():.2f}%.",
        f"Top performer(s): {', '.join(top['name'])} with {int(top['total'].iloc[0])}/300.",
        f"Strongest subject: {stats['average'].idxmax().capitalize()} "
        f"(average {stats['average'].max()}); weakest: {stats['average'].idxmin().capitalize()} "
        f"(average {stats['average'].min()}).",
    ]
    failed = df[df["grade"] == "F"]
    if len(failed):
        insights.append(f"{len(failed)} student(s) are below {PASS_PERCENTAGE}% and need support: "
                        + ", ".join(failed["name"]) + ".")
    else:
        insights.append("No student is below the pass percentage.")
    return insights


def grade_counts(df):
    order = ["A+", "A", "B", "C", "D", "F"]
    return df["grade"].value_counts().reindex(order, fill_value=0)


# --------------------------------------------------------------------------
# Input helpers (keep asking until the user gives valid input)
# --------------------------------------------------------------------------
def ask_roll(prompt="Enter Roll Number: "):
    while True:
        try:
            return clean_roll(input(prompt))
        except ValueError as err:
            print("Error:", err)


def ask_name(prompt="Enter Student Name: "):
    while True:
        try:
            return clean_name(input(prompt))
        except ValueError as err:
            print("Error:", err)


def ask_mark(subject, prompt=None, allow_blank=False):
    prompt = prompt or f"{subject} Marks: "
    while True:
        raw = input(prompt)
        if allow_blank and not raw.strip():
            return None
        try:
            return clean_mark(raw, f"{subject} marks")
        except ValueError as err:
            print("Error:", err)


# --------------------------------------------------------------------------
# Menu actions (interactive)
# --------------------------------------------------------------------------
def add_student_ui(students):
    roll = ask_roll()
    if any(s["roll"] == roll for s in students):
        print("Roll Number Already Exists!")
        return
    name = ask_name()
    python = ask_mark("Python")
    maths = ask_mark("Maths")
    english = ask_mark("English")
    add_student(students, roll, name, python, maths, english)
    save_students(students)
    print("Student Added Successfully!")


def display_students(students):
    if not students:
        print("No student records available!")
        return
    print_table(sorted(students, key=lambda s: s["roll"]))


def print_table(rows):
    header = f"{'Roll':<7}{'Name':<24}{'Python':>7}{'Maths':>7}{'English':>8}"
    print(header)
    print("-" * len(header))
    for s in rows:
        print(f"{s['roll']:<7}{s['name']:<24}{s['python']:>7}{s['maths']:>7}{s['english']:>8}")
    print(f"\nTotal students: {len(rows)}")


def search_student_ui(students):
    text = input("Enter Roll Number or Name: ")
    try:
        found = search_students(students, text)
    except ValueError as err:
        print(err if "not found" in str(err) else f"Error: {err}")
        return
    if found:
        print("Student Found:")
        print_table(found)
    else:
        print("Student Not Found!")


def update_student_ui(students):
    roll = ask_roll()
    try:
        student = find_student(students, roll)
    except ValueError:
        print("Student Not Found!")
        return
    print(f"Editing {student['name']} (press Enter to keep a value)")

    changes = {}
    while True:
        raw = input(f"New name [{student['name']}]: ")
        if not raw.strip():
            break
        try:
            changes["name"] = clean_name(raw)
            break
        except ValueError as err:
            print("Error:", err)
    for subject in SUBJECTS:
        mark = ask_mark(subject.capitalize(), f"New {subject.capitalize()} marks [{student[subject]}]: ",
                        allow_blank=True)
        if mark is not None:
            changes[subject] = mark

    update_student(students, roll, **changes)
    save_students(students)
    print("Record Updated Successfully!")


def delete_student_ui(students):
    roll = ask_roll()
    try:
        student = find_student(students, roll)
    except ValueError:
        print("Student Not Found!")
        return
    if input(f"Delete {student['name']}? (y/n): ").strip().lower() == "y":
        delete_student(students, roll)
        save_students(students)
        print("Student Deleted!")
    else:
        print("Deletion cancelled.")


def show_results(students):
    if not students:
        print("No student records available!")
        return
    df = build_dataframe(students)
    print("\n----- STUDENT RANKING -----")
    print(f"{'Rank':<6}{'Roll':<7}{'Name':<24}{'Total':>9}{'Percent':>10}{'Grade':>7}")
    for r in df.itertuples():
        print(f"{r.rank:<6}{r.roll:<7}{r.name:<24}{str(r.total) + '/300':>9}{r.percentage:>9.2f}%{r.grade:>7}")


def subject_average(students):
    if not students:
        print("No student records available!")
        return
    df = build_dataframe(students)
    print("\nSubject Statistics:")
    print(subject_statistics(df).to_string())
    print("\nGrade distribution:")
    print(grade_counts(df).to_string())
    print("\nInsights:")
    for line in generate_insights(df):
        print(" *", line)


# --------------------------------------------------------------------------
# Charts (Matplotlib)
# --------------------------------------------------------------------------
def create_charts(students, folder=None):
    """Save three labelled charts as PNG files and return their paths."""
    folder = folder or CHART_DIR
    if not students:
        print("No data available!")
        return []
    df = build_dataframe(students).sort_values("roll")
    os.makedirs(folder, exist_ok=True)
    paths = []

    def finish(name):
        plt.tight_layout()
        path = os.path.join(folder, name)
        plt.savefig(path, dpi=150)
        plt.close()
        paths.append(path)

    # 1. Grouped bars: subject marks per student
    plt.figure(figsize=(10, 5))
    x = range(len(df))
    width = 0.27
    for k, (subject, colour) in enumerate(zip(SUBJECTS, ["#1f6f8b", "#f0a202", "#2e8b57"])):
        plt.bar([i + (k - 1) * width for i in x], df[subject], width, label=subject.capitalize(), color=colour)
    plt.axhline(PASS_PERCENTAGE, color="#c8553d", linestyle="--", linewidth=1, label=f"Pass mark ({PASS_PERCENTAGE})")
    plt.xticks(list(x), [n.split()[0] for n in df["name"]], rotation=30)
    plt.ylim(0, 105)
    plt.xlabel("Students")
    plt.ylabel("Marks (out of 100)")
    plt.title("Student Performance Analysis - Marks by Subject")
    plt.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=4, frameon=False)
    finish("1_performance_chart.png")

    # 2. Subject averages
    stats = subject_statistics(df)
    plt.figure(figsize=(6, 4))
    bars = plt.bar([s.capitalize() for s in stats.index], stats["average"], color=["#1f6f8b", "#f0a202", "#2e8b57"])
    for bar, value in zip(bars, stats["average"]):
        plt.text(bar.get_x() + bar.get_width() / 2, value + 1, f"{value}", ha="center")
    plt.ylim(0, 105)
    plt.xlabel("Subject")
    plt.ylabel("Average marks")
    plt.title("Subject-wise Class Average")
    finish("2_subject_averages.png")

    # 3. Grade distribution
    counts = grade_counts(df)
    plt.figure(figsize=(6, 4))
    bars = plt.bar(counts.index, counts.values, color="#1f3a5f")
    for bar, value in zip(bars, counts.values):
        plt.text(bar.get_x() + bar.get_width() / 2, value + 0.05, str(int(value)), ha="center")
    plt.ylim(0, max(counts.max(), 1) + 1)
    plt.yticks(range(0, int(max(counts.max(), 1)) + 2))
    plt.xlabel("Grade")
    plt.ylabel("Number of students")
    plt.title("Grade Distribution")
    finish("3_grade_distribution.png")
    return paths


def chart_ui(students):
    for path in create_charts(students):
        print("Chart saved:", path)


# --------------------------------------------------------------------------
# Main menu
# --------------------------------------------------------------------------
MENU = """
===== STUDENT PERFORMANCE SYSTEM =====
1. Add Student
2. Display Students
3. Search Student
4. Update Student
5. Delete Student
6. Results and Rankings
7. Subject Average
8. Performance Chart
9. Exit"""

ACTIONS = {
    "1": add_student_ui,
    "2": display_students,
    "3": search_student_ui,
    "4": update_student_ui,
    "5": delete_student_ui,
    "6": show_results,
    "7": subject_average,
    "8": chart_ui,
}


def main():
    try:
        students = load_students()
    except (ValueError, OSError, csv.Error) as err:
        print("Could not load student records:", err)
        return

    while True:
        print(MENU)
        try:
            choice = input("Enter Your Choice: ").strip()
            if choice == "9":
                print("Thank You! All changes are saved in", os.path.basename(STUDENT_FILE))
                break
            action = ACTIONS.get(choice)
            if action:
                action(students)
            else:
                print("Invalid Choice! Please enter a number from 1 to 9.")
        except (EOFError, KeyboardInterrupt):
            print("\nInput closed. Exiting safely - saved data is not lost.")
            break
        except (OSError, csv.Error) as err:
            print("File error:", err)
        except ValueError as err:
            print("Error:", err)


if __name__ == "__main__":
    main()

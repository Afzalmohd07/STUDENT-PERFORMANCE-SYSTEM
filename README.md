# Student Performance Analysis System

A menu-driven Python application that manages student records, stores them in a **CSV file**,
calculates results and rankings with **Pandas**, and saves performance charts with **Matplotlib**.

**Authors:** Mohd Afzal (Roll No. 2601730346), Manav Chauhan (Roll No. 2601730375)  
**Project Guide:** Pinki Kumari
B.Tech Computer Science (AI/ML), KR Mangalam University, 2026-27

## Features
| Menu | Function |
|------|----------|
| 1 | Add a student (roll number, name, Python / Maths / English marks) |
| 2 | Display all students |
| 3 | Search by roll number or part of a name |
| 4 | Update name or marks (press Enter to keep a value) |
| 5 | Delete a student (with confirmation) |
| 6 | Results and rankings: total, percentage, grade, rank (equal totals share a rank) |
| 7 | Subject statistics (average, highest, lowest), grade distribution and insights |
| 8 | Save three charts into the `charts/` folder |
| 9 | Exit |

Records are saved to `students.csv` after every change.

## Requirements
* Python 3.9 or newer
* `pip install -r requirements.txt`

## How to run
```bash
python afzal_capstone.py              # start the application
python -m unittest -v test_capstone   # run the 36 automated tests
python run_demo.py                    # re-create the output traces in evidence/
```
On Linux/macOS use `python3`. Charts are saved as PNG files, so no display is needed.

## Rules used
* **Marks:** whole numbers from 0 to 100; roll number is a unique positive whole number
* **Name:** 1-40 characters, letters, spaces and . ' - only
* **Percentage:** total / 3.  **Grades:** A+ (90+), A (80-89.99), B (70-79.99), C (60-69.99), D (40-59.99), F (below 40)
* **Example:** Python 90, Maths 80, English 70 gives total 240/300, 80.00%, grade A

## Project structure
```
afzal_capstone.py   main application (one program, modular functions)
students.csv        sample records (10 fictional students)
test_capstone.py    automated tests: valid, invalid and boundary inputs
run_demo.py         scripted demo sessions that produce the output traces
charts/             generated PNG charts
evidence/           test results and console output traces
requirements.txt    pandas, matplotlib
```

## Error handling
Invalid input (letters instead of numbers, marks outside 0-100, duplicate roll numbers, empty names,
unknown roll numbers, damaged or missing CSV file) is reported with a clear message and the program
keeps running.

## Limitations and future improvements
Console interface only, three fixed subjects, CSV storage for a single user. Future work: graphical
interface, login system, PDF report cards and a database for many users.

## Privacy
All student names in `students.csv` are fictional. Do not publish real student names, roll numbers or marks.

"""
Automated tests for the Student Performance Analysis System.
Each test docstring has the form:  Test name :: Input :: Expected result
Run:  python -m unittest -v test_capstone
"""

import os
import tempfile
import unittest

import afzal_capstone as app


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "students.csv")
        self.students = []

    def tearDown(self):
        self.tmp.cleanup()

    def add(self, roll=1, name="Asha Rao", p=90, m=80, e=70):
        return app.add_student(self.students, roll, name, p, m, e)


class TestValid(Base):
    def test_01_add_valid(self):
        """Add student (valid) :: roll 1, name, marks 90/80/70 :: Record stored"""
        self.assertEqual(self.add()["name"], "Asha Rao")

    def test_02_name_cleaned(self):
        """Name cleaning :: '  asha    rao ' :: Stored as 'asha rao' (spaces fixed)"""
        self.assertEqual(self.add(name="  asha    rao ")["name"], "asha rao")

    def test_03_grade_example(self):
        """Grade example :: marks 90, 80, 70 :: Total 240, 80.0%, grade A"""
        self.assertEqual(app.calculate([90, 80, 70]), (240, 80.0, "A"))

    def test_04_save_and_load(self):
        """CSV round trip :: save two students, reload :: Same two students returned"""
        self.add(1)
        self.add(2, "O'Neil-Smith Jr.")
        app.save_students(self.students, self.path)
        self.assertEqual(app.load_students(self.path), self.students)

    def test_05_search_roll_and_name(self):
        """Search :: roll '1' and name 'rao' :: Student found both ways"""
        self.add()
        self.assertEqual(len(app.search_students(self.students, "1")), 1)
        self.assertEqual(len(app.search_students(self.students, "RAO")), 1)

    def test_06_update(self):
        """Update student :: new name and Python marks 100 :: Both changed"""
        self.add()
        s = app.update_student(self.students, 1, name="New Name", python=100)
        self.assertEqual((s["name"], s["python"]), ("New Name", 100))

    def test_07_delete(self):
        """Delete student :: existing roll 1 :: Record removed"""
        self.add()
        app.delete_student(self.students, 1)
        self.assertEqual(self.students, [])

    def test_08_ranking_order(self):
        """Ranking :: totals 240, 270, 150 :: Order Top, Mid, Low with ranks 1, 2, 3"""
        app.add_student(self.students, 1, "Mid", 80, 80, 80)
        app.add_student(self.students, 2, "Top", 90, 90, 90)
        app.add_student(self.students, 3, "Low", 50, 50, 50)
        df = app.build_dataframe(self.students)
        self.assertEqual((list(df["name"]), list(df["rank"])), (["Top", "Mid", "Low"], [1, 2, 3]))

    def test_09_shared_rank(self):
        """Tie ranking :: two students with equal totals :: Both get rank 1, next gets rank 3"""
        app.add_student(self.students, 1, "A One", 80, 80, 80)
        app.add_student(self.students, 2, "B Two", 80, 80, 80)
        app.add_student(self.students, 3, "C Three", 10, 10, 10)
        self.assertEqual(list(app.build_dataframe(self.students)["rank"]), [1, 1, 3])

    def test_10_subject_average(self):
        """Subject average :: Python marks 100 and 50 :: Average 75.0"""
        app.add_student(self.students, 1, "A One", 100, 0, 0)
        app.add_student(self.students, 2, "B Two", 50, 0, 0)
        self.assertEqual(app.subject_statistics(app.build_dataframe(self.students)).loc["python", "average"], 75.0)


class TestInvalid(Base):
    def test_11_duplicate_roll(self):
        """Duplicate roll :: add roll 1 twice :: Second add rejected"""
        self.add()
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.add()

    def test_12_marks_above_100(self):
        """Marks too high :: Python 101 :: Rejected"""
        with self.assertRaisesRegex(ValueError, "between 0 and 100"):
            self.add(p=101)

    def test_13_negative_marks(self):
        """Negative marks :: Maths -5 :: Rejected"""
        with self.assertRaises(ValueError):
            self.add(m=-5)

    def test_14_text_marks(self):
        """Non-numeric marks :: English 'abc' :: Rejected, no crash"""
        with self.assertRaisesRegex(ValueError, "whole number"):
            self.add(e="abc")

    def test_15_decimal_marks(self):
        """Decimal marks :: Python '85.5' :: Rejected (whole numbers only)"""
        with self.assertRaises(ValueError):
            self.add(p="85.5")

    def test_16_empty_marks(self):
        """Empty marks :: Maths '' :: Rejected"""
        with self.assertRaises(ValueError):
            self.add(m="")

    def test_17_empty_name(self):
        """Empty name :: '   ' :: Rejected"""
        with self.assertRaisesRegex(ValueError, "empty"):
            self.add(name="   ")

    def test_18_name_with_digits(self):
        """Name with digits :: 'Asha123' :: Rejected"""
        with self.assertRaises(ValueError):
            self.add(name="Asha123")

    def test_19_roll_text(self):
        """Roll not a number :: 'ABC' :: Rejected"""
        with self.assertRaisesRegex(ValueError, "whole number"):
            self.add(roll="ABC")

    def test_20_roll_zero_negative(self):
        """Roll zero / negative :: 0 and -4 :: Both rejected"""
        for bad in ("0", "-4"):
            with self.assertRaises(ValueError):
                app.clean_roll(bad)

    def test_21_unknown_roll(self):
        """Unknown roll :: update, delete and search roll 99 :: 'not found' for each"""
        for call in (lambda: app.update_student(self.students, 99, name="X Y"),
                     lambda: app.delete_student(self.students, 99),
                     lambda: app.search_students(self.students, "99")):
            with self.assertRaisesRegex(ValueError, "not found"):
                call()

    def test_22_empty_search(self):
        """Empty search :: '  ' :: ValueError, no crash"""
        with self.assertRaises(ValueError):
            app.search_students(self.students, "  ")

    def test_23_atomic_update(self):
        """Atomic update :: valid name + invalid marks 150 :: Name stays unchanged"""
        self.add()
        with self.assertRaises(ValueError):
            app.update_student(self.students, 1, name="Changed Name", maths=150)
        self.assertEqual(self.students[0]["name"], "Asha Rao")

    def test_24_failed_add_not_stored(self):
        """Failed add :: invalid marks :: Nothing added to the list"""
        with self.assertRaises(ValueError):
            self.add(p=500)
        self.assertEqual(self.students, [])


class TestBoundary(Base):
    def test_25_marks_0_and_100(self):
        """Marks boundary :: 0 and 100 :: Both accepted"""
        s = self.add(p=0, m=100, e=0)
        self.assertEqual((s["python"], s["maths"]), (0, 100))

    def test_26_marks_101_minus1(self):
        """Marks boundary :: -1 and 101 :: Both rejected"""
        for bad in ("-1", "101"):
            with self.assertRaises(ValueError):
                app.clean_mark(bad)

    def test_27_grade_boundaries(self):
        """Grade boundaries :: percentages 90, 80, 70, 60, 40 and just below :: A+, A, B, C, D / A, B, C, D, F"""
        at = [app.calculate([x] * 3)[2] for x in (90, 80, 70, 60, 40)]
        below = [app.calculate([x, x, x - 1])[2] for x in (90, 80, 70, 60, 40)]
        self.assertEqual((at, below), (["A+", "A", "B", "C", "D"], ["A", "B", "C", "D", "F"]))

    def test_28_max_name_length(self):
        """Name length boundary :: 40 and 41 letters :: 40 accepted, 41 rejected"""
        self.assertEqual(len(app.clean_name("a" * 40)), 40)
        with self.assertRaises(ValueError):
            app.clean_name("a" * 41)

    def test_29_roll_limits(self):
        """Roll boundary :: 1 and 999999 accepted, 1000000 rejected :: As stated"""
        self.assertEqual((app.clean_roll("1"), app.clean_roll("999999")), (1, 999999))
        with self.assertRaises(ValueError):
            app.clean_roll("1000000")

    def test_30_perfect_and_zero_totals(self):
        """Total boundary :: all 100 and all 0 :: 300 / 100.0 / A+ and 0 / 0.0 / F"""
        self.assertEqual(app.calculate([100, 100, 100]), (300, 100.0, "A+"))
        self.assertEqual(app.calculate([0, 0, 0]), (0, 0.0, "F"))


class TestFiles(Base):
    def test_31_missing_file(self):
        """Missing CSV :: load from a path that does not exist :: Empty list, no crash"""
        self.assertEqual(app.load_students(self.path), [])

    def test_32_bad_header(self):
        """Corrupted header :: CSV with wrong columns :: ValueError, no crash"""
        with open(self.path, "w") as f:
            f.write("a,b,c\n1,2,3\n")
        with self.assertRaises(ValueError):
            app.load_students(self.path)

    def test_33_damaged_and_duplicate_rows(self):
        """Damaged rows :: bad marks row, duplicate roll row, one good row :: Only the good row loads"""
        with open(self.path, "w") as f:
            f.write("roll,name,python,maths,english\n")
            f.write("1,Good Student,80,80,80\n")
            f.write("2,Bad Marks,abc,80,80\n")
            f.write("1,Duplicate Roll,70,70,70\n")
        self.assertEqual([s["roll"] for s in app.load_students(self.path)], [1])

    def test_34_empty_analysis(self):
        """Empty data :: no students :: Empty DataFrame and no charts, no crash"""
        self.assertTrue(app.build_dataframe([]).empty)
        self.assertEqual(app.create_charts([], self.tmp.name), [])

    def test_35_charts_created(self):
        """Chart generation :: sample students.csv :: Three PNG files created"""
        paths = app.create_charts(app.load_students("students.csv"), self.tmp.name)
        self.assertEqual(len(paths), 3)
        self.assertTrue(all(os.path.getsize(p) > 0 for p in paths))

    def test_36_sample_file(self):
        """Sample records :: load students.csv :: 10 valid records"""
        self.assertEqual(len(app.load_students("students.csv")), 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)

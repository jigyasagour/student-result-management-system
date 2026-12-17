from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from file_handler import FileHandler
from student import Student
from student_manager import (
    DuplicateRollNumberError,
    StudentManager,
    StudentNotFoundError,
)
from tests.test_file_handler import build_fictional_students


class TestStudentManager(unittest.TestCase):
    """Integration and CRUD tests for StudentManager using isolated test storage."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.csv_path = Path(self.temp_dir.name) / "test_students.csv"
        self.handler = FileHandler(self.csv_path)
        self.manager = StudentManager(self.handler)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_crud_lifecycle_and_persistence(self) -> None:
        marks = {
            "Math": 85,
            "Science": 90,
            "English": 80,
            "History": 75,
            "Computer Science": 95,
        }
        added = self.manager.add_student("101", "Aarav Sharma", marks)
        self.assertEqual(added.calculate_grade(), "B")

        fetched = self.manager.get_student("101")
        self.assertEqual(fetched.name, "Aarav Sharma")

        updated_marks = dict(marks, English=95, History=95)
        self.manager.update_student("101", name="Aarav S.", marks=updated_marks)

        reloaded_manager = StudentManager(FileHandler(self.csv_path))
        reloaded_student = reloaded_manager.get_student("101")
        self.assertEqual(reloaded_student.name, "Aarav S.")
        self.assertEqual(reloaded_student.calculate_grade(), "A")

        reloaded_manager.delete_student("101")
        with self.assertRaises(StudentNotFoundError):
            reloaded_manager.get_student("101")

    def test_duplicate_roll_number_rejected_case_insensitively(self) -> None:
        marks = {subject: 80 for subject in Student.SUBJECTS}
        self.manager.add_student("S101", "Student One", marks)
        with self.assertRaises(DuplicateRollNumberError):
            self.manager.add_student("s101", "Student Duplicate", marks)

    def test_sorting_search_and_summary_with_55_records(self) -> None:
        for student in build_fictional_students(55):
            self.manager.add_student(student.roll_number, student.name, student.marks)

        all_by_roll = self.manager.get_all_students(sort_by="roll_number")
        self.assertEqual(len(all_by_roll), 55)
        self.assertEqual(all_by_roll[0].roll_number, "101")
        self.assertEqual(all_by_roll[-1].roll_number, "155")

        by_pct_desc = self.manager.get_all_students(sort_by="percentage", descending=True)
        self.assertGreaterEqual(
            by_pct_desc[0].calculate_percentage(),
            by_pct_desc[-1].calculate_percentage(),
        )

        search_results = self.manager.search_students("Student 55")
        self.assertEqual(len(search_results), 1)
        self.assertEqual(search_results[0].roll_number, "155")

        summary = self.manager.get_class_summary()
        self.assertEqual(summary["total_students"], 55)
        self.assertEqual(
            summary["pass_count"] + summary["fail_count"],
            55,
        )
        self.assertEqual(
            sum(summary["grade_distribution"].values()),
            55,
        )


if __name__ == "__main__":
    unittest.main()

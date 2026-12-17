from __future__ import annotations

import unittest

from student import Student


class TestStudent(unittest.TestCase):
    """Unit tests for the Student model and validation rules."""

    def setUp(self) -> None:
        self.valid_marks = {
            "Math": 88,
            "Science": 92,
            "English": 79,
            "History": 85,
            "Computer Science": 96,
        }

    def test_valid_student_calculations(self) -> None:
        student = Student("101", "Aarav Sharma", self.valid_marks)
        self.assertEqual(student.roll_number, "101")
        self.assertEqual(student.name, "Aarav Sharma")
        self.assertEqual(student.calculate_total(), 440)
        self.assertEqual(student.calculate_percentage(), 88.0)
        self.assertEqual(student.calculate_grade(), "B")

    def test_grade_boundaries(self) -> None:
        cases = [
            (90, "A"),
            (89.8, "B"),
            (80, "B"),
            (70, "C"),
            (60, "D"),
            (59.8, "F"),
            (0, "F"),
            (100, "A"),
        ]
        for score, expected_grade in cases:
            marks = {subject: score for subject in Student.SUBJECTS}
            student = Student("200", "Boundary Tester", marks)
            self.assertEqual(student.calculate_grade(), expected_grade)

    def test_invalid_roll_and_name_rejected(self) -> None:
        with self.assertRaises(ValueError):
            Student("", "Valid Name", self.valid_marks)
        with self.assertRaises(ValueError):
            Student("101", "   ", self.valid_marks)

    def test_invalid_marks_rejected(self) -> None:
        bad_range = dict(self.valid_marks, Math=101)
        with self.assertRaises(ValueError):
            Student("101", "Aarav", bad_range)

        negative = dict(self.valid_marks, Science=-1)
        with self.assertRaises(ValueError):
            Student("101", "Aarav", negative)

        bool_mark = dict(self.valid_marks, English=True)
        with self.assertRaises(ValueError):
            Student("101", "Aarav", bool_mark)

        missing_subject = {"Math": 80, "Science": 80}
        with self.assertRaises(ValueError):
            Student("101", "Aarav", missing_subject)

    def test_update_is_atomic_on_invalid_input(self) -> None:
        student = Student("101", "Aarav Sharma", self.valid_marks)
        with self.assertRaises(ValueError):
            student.update(name="Valid New Name", marks=dict(self.valid_marks, Math=150))
        self.assertEqual(student.name, "Aarav Sharma")
        self.assertEqual(student.marks["Math"], 88)

    def test_dict_round_trip(self) -> None:
        student = Student("101", "Aarav Sharma", self.valid_marks)
        row = {k: str(v) for k, v in student.to_dict().items()}
        restored = Student.from_dict(row)
        self.assertEqual(restored.roll_number, student.roll_number)
        self.assertEqual(restored.name, student.name)
        self.assertEqual(restored.marks, student.marks)


if __name__ == "__main__":
    unittest.main()

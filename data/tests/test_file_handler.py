from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from file_handler import FileHandler
from student import Student


def build_fictional_students(count: int = 55) -> list[Student]:
    """Generate deterministic fictional students for isolated testing."""
    students: list[Student] = []
    for index in range(1, count + 1):
        roll = str(100 + index)
        base = 40 + ((index * 7) % 58)
        marks = {
            "Math": min(100, base),
            "Science": min(100, base + 2),
            "English": max(0, base - 3),
            "History": min(100, base + 1),
            "Computer Science": min(100, base + 4),
        }
        students.append(Student(roll, f"Test Student {index}", marks))
    return students


class TestFileHandler(unittest.TestCase):
    """Unit tests for CSV persistence in isolated temporary directories."""

    def test_creates_missing_file_with_headers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            csv_path = Path(tmp_dir) / "nested" / "students.csv"
            handler = FileHandler(csv_path)
            students = handler.load_students()
            self.assertEqual(students, [])
            self.assertTrue(csv_path.exists())

    def test_save_and_load_55_fictional_students(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            csv_path = Path(tmp_dir) / "students.csv"
            handler = FileHandler(csv_path)
            expected = build_fictional_students(55)

            handler.save_students(expected)
            loaded = handler.load_students()

            self.assertEqual(len(loaded), 55)
            self.assertEqual(loaded[0].roll_number, expected[0].roll_number)
            self.assertEqual(loaded[-1].marks, expected[-1].marks)

    def test_corrupted_csv_row_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            csv_path = Path(tmp_dir) / "students.csv"
            csv_path.write_text(
                "roll_number,name,Math,Science,English,History,Computer Science\n"
                "101,Bad Row,999,80,70,60,50\n",
                encoding="utf-8",
            )
            handler = FileHandler(csv_path)
            with self.assertRaises(ValueError):
                handler.load_students()


if __name__ == "__main__":
    unittest.main()

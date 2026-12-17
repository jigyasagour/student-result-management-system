from __future__ import annotations

from file_handler import FileHandler
from student import Student


class DuplicateRollNumberError(ValueError):
    """Raised when attempting to add a student with an existing roll number."""


class StudentNotFoundError(LookupError):
    """Raised when a requested student record cannot be found."""


class StudentManager:
    """Manages CRUD operations, sorting, searching, and analytics for students."""

    def __init__(self, file_handler: FileHandler | None = None) -> None:
        self.file_handler = file_handler if file_handler is not None else FileHandler()
        self._students: dict[str, Student] = {}
        self._load_initial_records()

    @staticmethod
    def _normalize_roll(roll_number: str) -> str:
        """Validate and normalize a roll number for case-insensitive lookup."""
        if not isinstance(roll_number, str) or not roll_number.strip():
            raise ValueError("Roll number must be a non-empty string.")
        return roll_number.strip().casefold()

    @staticmethod
    def _roll_sort_key(student: Student) -> tuple[int, int | str, str]:
        """Sort numeric roll numbers numerically, followed by alphanumeric roll numbers."""
        roll = student.roll_number
        if roll.isdigit():
            return (0, int(roll), roll.casefold())
        return (1, 0, roll.casefold())

    def _load_initial_records(self) -> None:
        """Load students from CSV storage and ensure roll numbers are unique."""
        loaded_students = self.file_handler.load_students()
        for student in loaded_students:
            key = self._normalize_roll(student.roll_number)
            if key in self._students:
                raise DuplicateRollNumberError(
                    f"Duplicate roll number '{student.roll_number}' found in CSV file."
                )
            self._students[key] = student

    def _persist(self) -> None:
        """Save current student records in roll-number order to CSV storage."""
        ordered_students = sorted(self._students.values(), key=self._roll_sort_key)
        self.file_handler.save_students(ordered_students)

    def add_student(
        self,
        roll_number: str,
        name: str,
        marks: dict[str, float],
    ) -> Student:
        """Create and persist a new student record with a unique roll number."""
        student = Student(roll_number=roll_number, name=name, marks=marks)
        key = self._normalize_roll(student.roll_number)
        if key in self._students:
            raise DuplicateRollNumberError(
                f"A student with roll number '{student.roll_number}' already exists."
            )
        self._students[key] = student
        self._persist()
        return student

    def get_student(self, roll_number: str) -> Student:
        """Retrieve a single student by roll number."""
        key = self._normalize_roll(roll_number)
        if key not in self._students:
            raise StudentNotFoundError(
                f"No student found with roll number '{roll_number.strip()}'."
            )
        return self._students[key]

    def get_all_students(
        self,
        sort_by: str = "roll_number",
        descending: bool = False,
    ) -> list[Student]:
        """Return all students sorted by 'roll_number' or 'percentage'."""
        students = list(self._students.values())
        if sort_by == "roll_number":
            return sorted(students, key=self._roll_sort_key, reverse=descending)
        if sort_by == "percentage":
            return sorted(
                students,
                key=lambda s: (s.calculate_percentage(), s.calculate_total()),
                reverse=descending,
            )
        raise ValueError("sort_by must be either 'roll_number' or 'percentage'.")

    def search_students(self, query: str) -> list[Student]:
        """Search students by partial roll number or name (case-insensitive)."""
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query must be a non-empty string.")
        needle = query.strip().casefold()
        matches = [
            student
            for student in self._students.values()
            if needle in student.roll_number.casefold()
            or needle in student.name.casefold()
        ]
        return sorted(matches, key=self._roll_sort_key)

    def update_student(
        self,
        roll_number: str,
        name: str | None = None,
        marks: dict[str, float] | None = None,
    ) -> Student:
        """Update an existing student's name and/or marks and save changes."""
        student = self.get_student(roll_number)
        student.update(name=name, marks=marks)
        self._persist()
        return student

    def delete_student(self, roll_number: str) -> Student:
        """Delete a student by roll number and save changes."""
        key = self._normalize_roll(roll_number)
        if key not in self._students:
            raise StudentNotFoundError(
                f"No student found with roll number '{roll_number.strip()}'."
            )
        removed_student = self._students.pop(key)
        self._persist()
        return removed_student

    def get_class_summary(self) -> dict[str, object]:
        """Calculate overall class statistics, grade distribution, and subject averages."""
        students = list(self._students.values())
        total_students = len(students)

        grade_distribution = {"A": 0, "B": 0, "C": 0, "D": 0, "F": 0}
        if total_students == 0:
            return {
                "total_students": 0,
                "class_average_percentage": 0.0,
                "highest_percentage": 0.0,
                "lowest_percentage": 0.0,
                "top_performers": [],
                "lowest_performers": [],
                "pass_count": 0,
                "fail_count": 0,
                "pass_rate": 0.0,
                "grade_distribution": grade_distribution,
                "subject_averages": {subject: 0.0 for subject in Student.SUBJECTS},
            }

        percentages = [student.calculate_percentage() for student in students]
        highest_pct = max(percentages)
        lowest_pct = min(percentages)

        top_performers = sorted(
            [s for s in students if s.calculate_percentage() == highest_pct],
            key=self._roll_sort_key,
        )
        lowest_performers = sorted(
            [s for s in students if s.calculate_percentage() == lowest_pct],
            key=self._roll_sort_key,
        )

        pass_count = 0
        for student in students:
            grade = student.calculate_grade()
            grade_distribution[grade] += 1
            if grade != "F":
                pass_count += 1

        fail_count = total_students - pass_count
        subject_averages = {
            subject: round(
                sum(student.marks[subject] for student in students) / total_students,
                2,
            )
            for subject in Student.SUBJECTS
        }

        return {
            "total_students": total_students,
            "class_average_percentage": round(sum(percentages) / total_students, 2),
            "highest_percentage": highest_pct,
            "lowest_percentage": lowest_pct,
            "top_performers": top_performers,
            "lowest_performers": lowest_performers,
            "pass_count": pass_count,
            "fail_count": fail_count,
            "pass_rate": round((pass_count / total_students) * 100, 2),
            "grade_distribution": grade_distribution,
            "subject_averages": subject_averages,
        }

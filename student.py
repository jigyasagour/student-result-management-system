from __future__ import annotations


class Student:
    """Represents a student and their academic results across five subjects."""

    SUBJECTS = (
        "Math",
        "Science",
        "English",
        "History",
        "Computer Science",
    )
    MAX_MARKS_PER_SUBJECT = 100

    def __init__(self, roll_number: str, name: str, marks: dict[str, float]) -> None:
        self.roll_number = self._validate_text(roll_number, "Roll number")
        self.name = self._validate_text(name, "Name")
        self.marks = self._validate_marks(marks)

    @staticmethod
    def _validate_text(value: str, field_name: str) -> str:
        """Ensure text fields like roll number and name are non-empty strings."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} must be a non-empty string.")
        return value.strip()

    @classmethod
    def _validate_marks(cls, marks: dict[str, float]) -> dict[str, float]:
        """Validate that all five subjects are present and marks are between 0 and 100."""
        if not isinstance(marks, dict):
            raise ValueError("Marks must be provided as a dictionary.")

        missing_subjects = [subject for subject in cls.SUBJECTS if subject not in marks]
        if missing_subjects:
            raise ValueError(
                f"Missing marks for subject(s): {', '.join(missing_subjects)}"
            )

        extra_subjects = [subject for subject in marks if subject not in cls.SUBJECTS]
        if extra_subjects:
            raise ValueError(
                f"Unknown subject(s): {', '.join(extra_subjects)}"
            )

        validated_marks: dict[str, float] = {}
        for subject in cls.SUBJECTS:
            score = marks[subject]
            if isinstance(score, bool) or not isinstance(score, (int, float)):
                raise ValueError(f"Marks for {subject} must be a number.")
            if not (0 <= score <= cls.MAX_MARKS_PER_SUBJECT):
                raise ValueError(
                    f"Marks for {subject} must be between 0 and {cls.MAX_MARKS_PER_SUBJECT}."
                )
            validated_marks[subject] = score

        return validated_marks

    def calculate_total(self) -> float:
        """Return the sum of marks across all five subjects."""
        return round(sum(self.marks.values()), 2)

    def calculate_percentage(self) -> float:
        """Return the overall percentage rounded to two decimal places."""
        max_total = len(self.SUBJECTS) * self.MAX_MARKS_PER_SUBJECT
        percentage = (self.calculate_total() / max_total) * 100
        return round(percentage, 2)

    def calculate_grade(self) -> str:
        """Return the letter grade based on the student's percentage."""
        percentage = self.calculate_percentage()
        if percentage >= 90:
            return "A"
        if percentage >= 80:
            return "B"
        if percentage >= 70:
            return "C"
        if percentage >= 60:
            return "D"
        return "F"

    def update(
        self,
        name: str | None = None,
        marks: dict[str, float] | None = None,
    ) -> None:
        """Validate and update the student's name and/or marks."""
        validated_name = (
            self._validate_text(name, "Name") if name is not None else self.name
        )
        validated_marks = (
            self._validate_marks(marks) if marks is not None else self.marks
        )
        self.name = validated_name
        self.marks = validated_marks

    def to_dict(self) -> dict[str, str | float]:
        """Serialize the student record and calculated results into a dictionary."""
        record: dict[str, str | float] = {
            "roll_number": self.roll_number,
            "name": self.name,
        }
        for subject in self.SUBJECTS:
            record[subject] = self.marks[subject]
        record["total"] = self.calculate_total()
        record["percentage"] = self.calculate_percentage()
        record["grade"] = self.calculate_grade()
        return record

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> Student:
        """Create a Student instance from a dictionary such as a CSV row."""
        if not isinstance(data, dict):
            raise ValueError("Student data must be a dictionary.")

        roll_number = data.get("roll_number")
        name = data.get("name")
        if not isinstance(roll_number, str) or not isinstance(name, str):
            raise ValueError("Roll number and name must be strings.")

        parsed_marks: dict[str, float] = {}
        for subject in cls.SUBJECTS:
            if (
                subject not in data
                or data[subject] is None
                or str(data[subject]).strip() == ""
            ):
                raise ValueError(f"Missing mark for {subject}.")
            raw_value = data[subject]
            if isinstance(raw_value, bool):
                raise ValueError(f"Marks for {subject} must be a number.")
            try:
                numeric_value = float(str(raw_value).strip())
            except ValueError as exc:
                raise ValueError(f"Invalid mark '{raw_value}' for {subject}.") from exc

            parsed_marks[subject] = (
                int(numeric_value)
                if numeric_value.is_integer()
                else round(numeric_value, 2)
            )

        return cls(roll_number=roll_number, name=name, marks=parsed_marks)

    def display_details(self) -> None:
        """Print a formatted summary of the student's marks and result."""
        max_total = len(self.SUBJECTS) * self.MAX_MARKS_PER_SUBJECT
        print("=" * 40)
        print(f"Roll Number : {self.roll_number}")
        print(f"Name        : {self.name}")
        print("-" * 40)
        print("Subject Marks:")
        for subject, mark in self.marks.items():
            print(f"  {subject:<18}: {mark} / {self.MAX_MARKS_PER_SUBJECT}")
        print("-" * 40)
        print(f"Total Marks : {self.calculate_total()} / {max_total}")
        print(f"Percentage  : {self.calculate_percentage():.2f}%")
        print(f"Grade       : {self.calculate_grade()}")
        print("=" * 40)


if __name__ == "__main__":
    # Example 1: Valid student record
    student = Student(
        roll_number="101",
        name="Aarav Sharma",
        marks={
            "Math": 88,
            "Science": 92,
            "English": 79,
            "History": 85,
            "Computer Science": 96,
        },
    )
    student.display_details()

    # Example 2: Invalid marks (triggers validation)
    print("\nTesting invalid marks validation:")
    try:
        invalid_student = Student(
            roll_number="102",
            name="Priya Verma",
            marks={
                "Math": 105,
                "Science": 80,
                "English": 75,
                "History": 90,
                "Computer Science": 85,
            },
        )
    except ValueError as error:
        print(f"Validation Error: {error}")